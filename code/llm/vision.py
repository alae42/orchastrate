"""Gemini vision calls for the one-time creative cache.

Images are sent inline; videos are uploaded through the Files API (deleted after use). If the
upload path fails, frames sampled every 0.5 s with OpenCV are sent as labelled images instead.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import config
from llm.client import (ProviderCallFailed, QuotaExhausted, classify_error, http_status,  # noqa: F401
                        parse_json_text, safe_error)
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


def sample_frames(path: Path, every_s: float = 0.5, max_frames: int = 80,
                  start_s: float = 0.0, end_s: float | None = None) -> list[tuple[float, bytes]]:
    """JPEG frames every `every_s` seconds between start_s and end_s (default: the whole video),
    labelled with their time from the start of the video."""
    import cv2
    cap = cv2.VideoCapture(str(path))
    out = []
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        total = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
        stop = min(end_s, total / fps) if (end_s is not None and total and fps) else (end_s if end_s is not None else (total / fps if total and fps else None))
        span = (stop - start_s) if stop is not None else None
        if span:  # spread at most max_frames over the span, not just its first max_frames * every_s
            every_s = max(every_s, math.ceil(span / max_frames * 100) / 100)
        t = start_s
        while len(out) < max_frames and (stop is None or t <= stop + 1e-6):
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


class VisionClient:
    """Gemini calls for media. GEMINI_VISION_MODEL lists models tried in order: when one's daily
    quota is used up, or it is overloaded on every retry, the next one takes over."""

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
        self.pos = 0
        self.min_interval_s = min_interval_s
        self._last = 0.0

    @property
    def model(self) -> str:
        return self.models[self.pos]

    def _next_model(self, why: str) -> bool:
        if self.pos + 1 >= len(self.models):
            return False
        print(f"{why} for {self.model}; continuing with {self.models[self.pos + 1]}", flush=True)
        self.pos += 1
        return True

    def _throttle(self) -> None:
        wait = self.min_interval_s - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.time()

    def _generate(self, contents: list, attempts: int = 6) -> tuple[dict, dict]:
        from google.genai import types
        delay = 15.0
        last = None
        attempt = 0
        while attempt < attempts:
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
                kind = classify_error(exc)
                if kind == "exhausted":
                    if self._next_model("daily quota used up"):
                        attempt = 0  # a fresh model gets its own retries
                        continue
                    raise QuotaExhausted("daily request quota used up for every listed model") from None
                if kind == "fatal":
                    raise ProviderCallFailed(f"vision call failed: {safe_error(exc)}") from None
                last = exc  # per-minute 429, 5xx, timeout, unparsable JSON: back off and retry
                if attempt >= attempts:
                    break
                time.sleep(delay)
                delay = min(delay * 2, 120)
        if (http_status(last) in (500, 502, 503, 504) or "timeout" in type(last).__name__.lower()) and self._next_model("overloaded on every retry"):
            return self._generate(contents, attempts)
        raise ProviderCallFailed(f"vision call failed: {safe_error(last)}")

    def _upload(self, path: Path):
        f = self.client.files.upload(file=str(path))
        for _ in range(60):
            state = str(getattr(getattr(f, "state", None), "name", getattr(f, "state", "")))
            if "ACTIVE" in state:
                return f
            if "FAILED" in state:
                break
            time.sleep(2)
            f = self.client.files.get(name=f.name)
        try:
            self.client.files.delete(name=f.name)
        except Exception:
            pass
        raise ProviderCallFailed("vision upload failed: file processing did not finish")

    def ask_media(self, paths: list[Path], prompt: str, image_bytes: dict | None = None,
                  video_windows: dict | None = None) -> tuple[dict, dict, str]:
        """One JSON answer about the given media. Images go inline (image_bytes can replace a file's
        bytes, e.g. with the cropped render a rule says is shown); videos go through the Files API
        (deleted afterwards). If an upload or the call fails, videos are sent as labelled frames."""
        from google.genai import types
        image_bytes = image_bytes or {}
        if video_windows:  # only the part that played: frames from that window, nothing else
            parts: list = []
            for p in paths:
                if p.suffix.lower() == ".mp4" and p in video_windows:
                    start, end = video_windows[p]
                    parts.append(f"Frames of {p.name} from the window that played ({start:.1f}s to {end:.1f}s):")
                    for t, jpg in sample_frames(p, every_s=0.5, start_s=start, end_s=end):
                        parts.append(f"Frame at {int(t // 60):02d}:{t % 60:04.1f}")
                        parts.append(types.Part.from_bytes(data=jpg, mime_type="image/jpeg"))
                elif p.suffix.lower() != ".mp4":
                    parts.append(_image_part(p, image_bytes.get(p)))
            out, usage = self._generate(parts + [prompt])
            return out, usage, "window_frames"
        uploaded = []
        try:
            parts: list = []
            for p in paths:
                if p.suffix.lower() == ".mp4":
                    uploaded.append(self._upload(p))
                    parts.append(uploaded[-1])
                else:
                    parts.append(_image_part(p, image_bytes.get(p)))
            out, usage = self._generate(parts + [prompt])
            return out, usage, "files_api" if uploaded else "inline_image"
        except QuotaExhausted:
            raise
        except Exception:
            if not any(p.suffix.lower() == ".mp4" for p in paths):
                raise
        finally:
            for f in uploaded:
                try:
                    self.client.files.delete(name=f.name)
                except Exception:
                    pass
        parts = []
        for p in paths:
            if p.suffix.lower() != ".mp4":
                parts.append(_image_part(p, image_bytes.get(p)))
                continue
            parts.append(f"Frames of {p.name}:")
            for t, jpg in sample_frames(p):
                parts.append(f"Frame at {int(t // 60):02d}:{t % 60:04.1f}")
                parts.append(types.Part.from_bytes(data=jpg, mime_type="image/jpeg"))
        out, usage = self._generate(parts + [prompt + "\nVideos above are given as frames sampled at regular "
                                                      "intervals, labelled with their timestamps; there is no audio."])
        return out, usage, "frames"


def _image_part(path: Path, data: bytes | None = None):
    from google.genai import types
    if data is not None:  # prepared bytes are always encoded as JPEG
        return types.Part.from_bytes(data=data, mime_type="image/jpeg")
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return types.Part.from_bytes(data=path.read_bytes(), mime_type=mime)


def describe(vc: VisionClient, path: Path) -> tuple[dict, dict, str]:
    """Generic description of one media file for cache/creatives.json."""
    prompt = load_prompt("describe_video" if path.suffix.lower() == ".mp4" else "describe_image")
    return vc.ask_media([path], prompt)
