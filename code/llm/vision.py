"""Gemini vision calls for the one-time creative cache.

Images are sent inline; videos are uploaded through the Files API (deleted after use). If the
upload path fails, frames sampled every 0.5 s with OpenCV are sent as labelled images instead.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import config
from llm.client import parse_json_text
from llm.prompts import load_prompt


def video_duration_s(path: Path) -> float | None:
    """True duration from the container (frames / fps), the ground truth for timestamps."""
    try:
        import cv2
    except ImportError:
        return None
    cap = cv2.VideoCapture(str(path))
    try:
        frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if frames and fps:
            return round(frames / fps, 2)
        return None
    finally:
        cap.release()


def sample_frames(path: Path, every_s: float = 0.5, max_frames: int = 80) -> list[tuple[float, bytes]]:
    import cv2
    cap = cv2.VideoCapture(str(path))
    out = []
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        total = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
        if total and fps:  # spread the frames over the whole video, not just its first 40 s
            every_s = max(every_s, round(total / fps / max_frames, 2))
        t = 0.0
        while len(out) < max_frames and (not total or t * fps < total):
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, frame = cap.read()
            if not ok:
                break
            h, w = frame.shape[:2]
            scale = 640.0 / max(h, w)
            if scale < 1:
                frame = cv2.resize(frame, (int(w * scale), int(h * scale)))
            ok, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            if ok:
                out.append((round(t, 1), buf.tobytes()))
            t += every_s
    finally:
        cap.release()
    return out


class QuotaExhausted(RuntimeError):
    """The daily request quota is used up: retrying today cannot succeed."""


def _error_kind(exc: Exception) -> str:
    """Classify an API error without printing its text (messages can echo request details)."""
    code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    text = str(exc)
    if code == 429 and "perday" in text.replace(" ", "").lower():
        return "daily_quota"
    if code in (429, 500, 502, 503, 504) or "timed out" in text.lower() or "timeout" in type(exc).__name__.lower():
        return "retry"
    if code in (400, 401, 403, 404):
        return "fatal"
    return "retry"


class VisionClient:
    def __init__(self, min_interval_s: float = 13.0, timeout_s: float = 240.0):
        from google import genai
        from google.genai import types
        key = config.env("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is not set")
        # Without a timeout a call to an overloaded model can hang for minutes.
        self.client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=int(timeout_s * 1000)))
        self.models = config.vision_models()
        if not self.models:
            raise RuntimeError("GEMINI_VISION_MODEL is not set in .env")
        self.model = self.models[0]
        self.exhausted: list[str] = []
        self.min_interval_s = min_interval_s
        self._last = 0.0

    def _next_model(self) -> bool:
        """The current model's daily quota is used up: move to the next listed model, if any."""
        self.exhausted.append(self.model)
        rest = [m for m in self.models if m not in self.exhausted]
        if not rest:
            return False
        print(f"daily quota used up for {self.model}; continuing with {rest[0]}", flush=True)
        self.model = rest[0]
        return True

    def _throttle(self) -> None:
        wait = self.min_interval_s - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.time()

    def _generate(self, contents: list) -> tuple[dict, dict]:
        from google.genai import types
        delay = 15.0
        last = None
        attempt = 0
        while attempt < 6:
            attempt += 1
            self._throttle()
            try:
                resp = self.client.models.generate_content(
                    model=self.model, contents=contents,
                    config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0))
                um = resp.usage_metadata
                thinking = getattr(um, "thoughts_token_count", 0) or 0
                usage = {"input_tokens": getattr(um, "prompt_token_count", 0) or 0,
                         # thinking tokens are billed as output tokens
                         "output_tokens": (getattr(um, "candidates_token_count", 0) or 0) + thinking,
                         "thinking_tokens": thinking}
                return parse_json_text(resp.text), usage
            except Exception as exc:
                kind = _error_kind(exc)
                if kind == "daily_quota":
                    if self._next_model():
                        attempt = 0  # a fresh model gets its own retries
                        continue
                    raise QuotaExhausted("daily request quota used up for every listed model") from None
                if kind == "fatal":
                    raise RuntimeError(f"vision call failed: {type(exc).__name__} {getattr(exc, 'code', '')}") from None
                last = exc  # 429 per minute / 5xx / timeout: back off and retry
                time.sleep(delay)
                delay = min(delay * 2, 120)
        raise RuntimeError(f"vision call failed: {type(last).__name__} {getattr(last, 'code', '')}")

    def describe_image(self, path: Path) -> tuple[dict, dict]:
        from google.genai import types
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        part = types.Part.from_bytes(data=path.read_bytes(), mime_type=mime)
        return self._generate([part, load_prompt("describe_image")])

    def describe_video(self, path: Path) -> tuple[dict, dict, str]:
        """Returns (description, usage, method). Tries the Files API first, then sampled frames."""
        try:
            f = self.client.files.upload(file=str(path))
            try:
                for _ in range(60):
                    state = getattr(getattr(f, "state", None), "name", str(getattr(f, "state", "")))
                    if "ACTIVE" in str(state):
                        break
                    if "FAILED" in str(state):
                        raise RuntimeError("file processing failed")
                    time.sleep(2)
                    f = self.client.files.get(name=f.name)
                desc, usage = self._generate([f, load_prompt("describe_video")])
                return desc, usage, "files_api"
            finally:
                try:
                    self.client.files.delete(name=f.name)
                except Exception:
                    pass
        except QuotaExhausted:
            raise
        except Exception:
            from google.genai import types
            parts: list = []
            for t, jpg in sample_frames(path):
                parts.append(f"Frame at {int(t // 60):02d}:{t % 60:04.1f}")
                parts.append(types.Part.from_bytes(data=jpg, mime_type="image/jpeg"))
            parts.append(load_prompt("describe_video") + "\nThe frames above were sampled at regular intervals and"
                         " are labelled with their timestamps; there is no audio, so leave audio_summary empty.")
            desc, usage = self._generate(parts)
            return desc, usage, "frames"


def describe(vc: VisionClient, path: Path) -> tuple[dict, dict, str]:
    if path.suffix.lower() == ".mp4":
        return vc.describe_video(path)
    desc, usage = vc.describe_image(path)
    return desc, usage, "inline_image"


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)
