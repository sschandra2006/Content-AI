"""
Public AI Diffusion & Procedural Image Provider for ContentAI.
Generates images with $0 API token costs using public diffusion backends (Pollinations FLUX)
with automatic fallback to high-aesthetic deterministic Pillow procedural rendering.
"""
import io
import math
import random
import urllib.parse
import logging
from typing import Tuple
import httpx
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from content_ai.images.models import SocialImageRequest
from content_ai.images.providers.base import AbstractImageProvider

logger = logging.getLogger(__name__)


class PublicAIDiffusionAdapter(AbstractImageProvider):
    """Adapter for free public AI diffusion endpoints with aesthetic procedural fallback."""

    def __init__(self):
        self.endpoint_template = "https://image.pollinations.ai/prompt/{prompt}"

    def generate(self, request: SocialImageRequest, target_w: int, target_h: int) -> Tuple[bytes, str, float]:
        seed = request.seed if request.seed is not None else random.randint(1, 999999)
        clean_prompt = request.prompt.strip()

        # 1. Attempt public diffusion generation via Pollinations FLUX
        try:
            encoded_prompt = urllib.parse.quote(clean_prompt)
            url = f"{self.endpoint_template.format(prompt=encoded_prompt)}?width={target_w}&height={target_h}&nologo=true&seed={seed}&model=flux"
            logger.info(f"Generating image via Public AI Diffusion: {url[:90]}...")
            with httpx.Client(timeout=30.0, follow_redirects=True) as client:
                res = client.get(url)
                if res.status_code == 200 and len(res.content) > 2000:
                    content_type = res.headers.get("content-type", "image/jpeg")
                    if "image" in content_type:
                        mime = "image/png" if "png" in content_type else "image/jpeg"
                        return res.content, mime, 0.0
        except Exception as e:
            logger.warning(f"Public AI diffusion remote request failed ({e}). Running aesthetic procedural renderer.")

        # 2. High-aesthetic procedural renderer fallback (deterministic, offline-safe)
        img_bytes = self._generate_procedural_image(clean_prompt, target_w, target_h, seed, request.style)
        return img_bytes, "image/png", 0.0

    def _generate_procedural_fallback(self, request: SocialImageRequest, target_w: int, target_h: int) -> Tuple[bytes, str, float]:
        """Direct helper for procedural image generation fallback."""
        seed = request.seed if request.seed is not None else 42
        img_bytes = self._generate_procedural_image(request.prompt, target_w, target_h, seed, request.style)
        return img_bytes, "image/png", 0.0

    def _generate_procedural_image(self, prompt: str, width: int, height: int, seed: int, style: str) -> bytes:
        """Synthesizes high-aesthetic editorial gradient background with geometric flourishes."""
        random.seed(seed)
        img = Image.new("RGBA", (width, height), (13, 17, 23, 255))
        draw = ImageDraw.Draw(img)

        # Draw deep luxury obsidian background gradient
        c_top = (9, 13, 22)
        c_bottom = (17, 24, 39)
        for y in range(height):
            ratio = y / height
            r = int(c_top[0] * (1 - ratio) + c_bottom[0] * ratio)
            g = int(c_top[1] * (1 - ratio) + c_bottom[1] * ratio)
            b = int(c_top[2] * (1 - ratio) + c_bottom[2] * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

        # Ambient color glow blobs
        accent_color = (56, 189, 248, 45) if "tech" in prompt.lower() or "code" in prompt.lower() else (255, 223, 0, 35)
        glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow)

        cx, cy = int(width * 0.75), int(height * 0.65)
        radius = int(min(width, height) * 0.45)
        glow_draw.ellipse(
            [cx - radius, cy - radius, cx + radius, cy + radius],
            fill=accent_color
        )
        glow = glow.filter(ImageFilter.GaussianBlur(radius=80))
        img = Image.alpha_composite(img, glow)

        # Subtle hairline geometric grid
        grid_draw = ImageDraw.Draw(img)
        step = 80
        for x in range(0, width, step):
            grid_draw.line([(x, 0), (x, height)], fill=(255, 255, 255, 8), width=1)
        for y in range(0, height, step):
            grid_draw.line([(0, y), (width, y)], fill=(255, 255, 255, 8), width=1)

        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="PNG")
        return buf.getvalue()
