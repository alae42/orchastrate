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


class VisionClient:
    def __init__(self, min_interval_s: float = 13.0):
        from google import genai
        key = config.env("GEMINI_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is not set")
        self.client = genai.Client(api_key=key)
        self.model = config.model_for_provider("gemini", "vision")
        if not self.model:
            raise RuntimeError("GEMINI_VISION_MODEL is not set in .env")
        self.min_interval_s = min_interval_s
        self._last = 0.0

    def _throttle(self) -> None:
        wait = self.min_interval_s - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.time()

    def _generate(self, contents: list) -> tuple[dict, dict]:
        from google.genai import types
        delay = 15.0
        last = None
        for _attempt in range(6):
            self._throttle()
            try:
                resp = self.client.models.generate_content(
                    model=self.model, contents=contents,
                    config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0))
                um = resp.usage_metadata
                usage = {"input_tokens": getattr(um, "prompt_token_count", 0) or 0,
                         "output_tokens": getattr(um, "candidates_token_count", 0) or 0}
                return parse_json_text(resp.text), usage
            except Exception as exc:  # 429 / 5xx: back off and retry
                last = exc
                time.sleep(delay)
                delay = min(delay * 2, 120)
        raise RuntimeError(f"vision call failed: {type(last).__name__}")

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
        except Exception:
            from google.genai import types
            parts: list = []
            for t, jpg in sample_frames(path):
                parts.append(f"Frame at {int(t // 60):02d}:{t % 60:04.1f}")
                parts.append(types.Part.from_bytes(data=jpg, mime_type="image/jpeg"))
            parts.append(load_prompt("describe_video") + "\nThe frames above were sampled every 0.5 s with their timestamps.")
            desc, usage = self._generate(parts)
            return desc, usage, "frames"


def describe(vc: VisionClient, path: Path) -> tuple[dict, dict, str]:
    if path.suffix.lower() == ".mp4":
        return vc.describe_video(path)
    desc, usage = vc.describe_image(path)
    return desc, usage, "inline_image"


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)
