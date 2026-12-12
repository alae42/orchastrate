"""Media questions through an OpenAI-compatible vision model (used for the targeted rule checks
when RULE_CHECK_MODEL names one, e.g. deepseek:deepseek-flash).

Same interface as llm.vision.VisionClient.ask_media. Images are sent as JPEG data URLs (scaled
down to keep tokens low); videos as frames sampled from the window that played, or from the whole
video, each labelled with its time. There is no audio on this path.
"""
from __future__ import annotations

import base64
import time
from pathlib import Path

import config
from llm.client import ProviderCallFailed, QuotaExhausted, classify_error, parse_json_text, safe_error
from llm.vision import sample_frames


def _jpeg(data: bytes, max_side: int = 1024) -> bytes:
    """Re-encode as JPEG no larger than max_side pixels on its longer side."""
    import cv2
    import numpy as np
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return data
    h, w = img.shape[:2]
    scale = max_side / max(h, w)
    if scale < 1:
        img = cv2.resize(img, (int(w * scale), int(h * scale)))
    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
    return buf.tobytes() if ok else data


def _image(data: bytes) -> dict:
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(data).decode()}}


def _text(t: str) -> dict:
    return {"type": "text", "text": t}


class OpenAIMediaClient:
    def __init__(self, provider: str, model: str, timeout_s: float = 240.0):
        from openai import OpenAI
        key_var = config.PROVIDER_KEY_VAR.get(provider, f"{provider.upper()}_API_KEY")
        key = config.env(key_var)
        if not key:
            raise RuntimeError(f"{key_var} is not set")
        self.provider, self.model = provider, model
        self.client = OpenAI(api_key=key, base_url=config.base_url_for_provider(provider), timeout=timeout_s, max_retries=0)

    def _create(self, content: list, max_tokens: int) -> dict:
        delay, last = 2.0, None
        for attempt in range(1, 7):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model, temperature=0, max_tokens=max_tokens, response_format={"type": "json_object"},
                    messages=[{"role": "user", "content": content}])
                return resp.model_dump()
            except Exception as exc:
                kind = classify_error(exc)
                if kind == "exhausted":
                    raise QuotaExhausted(f"{self.provider}:{self.model} quota or balance used up") from None
                if kind == "fatal":
                    raise ProviderCallFailed(f"media call failed: {safe_error(exc)}") from None
                last = exc
                if attempt < 6:
                    time.sleep(delay)
                    delay = min(delay * 2, 60)
        raise ProviderCallFailed(f"media call failed: {safe_error(last)}")

    def ask_media(self, paths: list[Path], prompt: str, image_bytes: dict | None = None,
                  video_windows: dict | None = None) -> tuple[dict, dict, str]:
        image_bytes = image_bytes or {}
        video_windows = video_windows or {}
        content: list = []
        has_video = False
        for p in paths:
            if p.suffix.lower() == ".mp4":
                has_video = True
                start, end = video_windows.get(p, (0.0, None))
                label = f"from the window that played ({start:.1f}s to {end:.1f}s)" if p in video_windows else "sampled over the whole video"
                content.append(_text(f"Frames of {p.name} {label}:"))
                for t, jpg in sample_frames(p, every_s=0.5, start_s=start, end_s=end):
                    content.append(_text(f"Frame at {int(t // 60):02d}:{t % 60:04.1f}"))
                    content.append(_image(jpg))
            else:
                content.append(_text(f"Image {p.name}:"))
                content.append(_image(_jpeg(image_bytes.get(p) or p.read_bytes())))
        note = ("\nVideos are given as frames labelled with their time; there is no audio." if has_video else "")
        content.append(_text(prompt + note))
        max_tokens = 16000
        while True:
            data = self._create(content, max_tokens)
            choice = (data.get("choices") or [{}])[0]
            text = (choice.get("message") or {}).get("content") or ""
            try:
                out = parse_json_text(text)
                break
            except Exception:
                if choice.get("finish_reason") == "length" and max_tokens < 64000:
                    max_tokens *= 2  # reasoning used the budget: ask again with more room
                    continue
                raise ProviderCallFailed("media call failed: the answer was not valid JSON") from None
        u = data.get("usage") or {}
        prompt_tok = int(u.get("prompt_tokens") or 0)
        out_tok = max(int(u.get("completion_tokens") or 0), int(u.get("total_tokens") or 0) - prompt_tok)
        usage = {"input_tokens": prompt_tok, "output_tokens": out_tok,
                 "thinking_tokens": int((u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0),
                 "cached_tokens": int(u.get("prompt_cache_hit_tokens") or 0)}
        method = "window_frames" if video_windows else ("frames" if has_video else "inline_image")
        return out, usage, method
