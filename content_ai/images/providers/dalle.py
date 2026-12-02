"""
OpenAI DALL-E 3 Image Generation Adapter for ContentAI.
"""
import os
import io
import logging
from typing import Tuple
import httpx

from content_ai.images.models import SocialImageRequest
from content_ai.images.providers.base import AbstractImageProvider

logger = logging.getLogger(__name__)


class OpenAIDalleAdapter(AbstractImageProvider):
    """Adapter for OpenAI DALL-E 3 API."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate(self, request: SocialImageRequest, target_w: int, target_h: int) -> Tuple[bytes, str, float]:
        if not self.is_configured():
            raise ValueError("OPENAI_API_KEY is not configured.")

        # Map to DALL-E 3 supported dimensions
        if target_w == target_h:
            size_str = "1024x1024"
        elif target_w > target_h:
            size_str = "1792x1024"
        else:
            size_str = "1024x1792"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "dall-e-3",
            "prompt": request.prompt[:1000],
            "n": 1,
            "size": size_str,
            "quality": "standard",
            "response_format": "b64_json"
        }

        with httpx.Client(timeout=60.0) as client:
            res = client.post("https://api.openai.com/v1/images/generations", headers=headers, json=payload)
            res.raise_for_status()
            data = res.json()
            import base64
            img_b64 = data["data"][0]["b64_json"]
            raw_bytes = base64.b64decode(img_b64)
            return raw_bytes, "image/png", 0.040
