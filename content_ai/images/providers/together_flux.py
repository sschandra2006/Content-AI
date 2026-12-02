"""
Together AI FLUX.1 Diffusion Adapter for ContentAI.
"""
import os
import logging
from typing import Tuple
import httpx

from content_ai.images.models import SocialImageRequest
from content_ai.images.providers.base import AbstractImageProvider

logger = logging.getLogger(__name__)


class TogetherFluxAdapter(AbstractImageProvider):
    """Adapter for Together AI FLUX.1 [schnell] / [dev] models."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("TOGETHER_API_KEY")
        self.model = os.getenv("TOGETHER_FLUX_MODEL", "black-forest-labs/FLUX.1-schnell-Free")

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate(self, request: SocialImageRequest, target_w: int, target_h: int) -> Tuple[bytes, str, float]:
        if not self.is_configured():
            raise ValueError("TOGETHER_API_KEY is not configured.")

        # FLUX models expect dimensions divisible by 16 or 32
        w = (target_w // 32) * 32
        h = (target_h // 32) * 32

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "prompt": request.prompt,
            "width": w,
            "height": h,
            "steps": 4 if "schnell" in self.model else 28,
            "n": 1,
            "response_format": "b64_json"
        }

        with httpx.Client(timeout=45.0) as client:
            res = client.post("https://api.together.xyz/v1/images/generations", headers=headers, json=payload)
            res.raise_for_status()
            data = res.json()
            import base64
            b64_data = data["data"][0]["b64_json"]
            raw_bytes = base64.b64decode(b64_data)
            return raw_bytes, "image/png", 0.003
