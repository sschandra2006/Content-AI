"""
Master Social Media Image Generation Engine for ContentAI.
Orchestrates optical prompt enhancement, multi-provider generative synthesis,
Pillow typography compositing, and platform format exporting.
"""
from pathlib import Path
from typing import Optional, Dict, Any
import logging

from config import settings
from content_ai.images.models import (
    SocialImageRequest, SocialImageResponse, SocialPostFormat, POST_DIMENSION_MAP
)
from content_ai.images.optical_director import OpticalPromptDirector
from content_ai.images.compositor import SocialImageCompositor
from content_ai.images.providers.public_ai import PublicAIDiffusionAdapter
from content_ai.images.providers.dalle import OpenAIDalleAdapter
from content_ai.images.providers.together_flux import TogetherFluxAdapter

logger = logging.getLogger(__name__)


class SocialImageEngine:
    """Master generation engine for social media static feed images and graphics."""

    def __init__(self):
        self.public_ai = PublicAIDiffusionAdapter()
        self.dalle = OpenAIDalleAdapter()
        self.together_flux = TogetherFluxAdapter()
        self.compositor = SocialImageCompositor

    def generate_post_image(
        self,
        request: SocialImageRequest,
        output_png_path: Optional[str] = None
    ) -> SocialImageResponse:
        """Executes end-to-end social image generation and post compositing."""
        if not request.prompt or not request.prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        w, h = POST_DIMENSION_MAP.get(request.format_type, (1080, 1350))

        # 1. Expand prompt with physical camera optics & lighting
        expanded_prompt = OpticalPromptDirector.expand_prompt(
            raw_prompt=request.prompt,
            style=request.style,
            reserve_negative_space=request.reserve_negative_space
        )
        working_req = request.model_copy(update={"prompt": expanded_prompt})

        # 2. Route to provider
        provider_name = "public_ai"
        cost = 0.0

        if request.provider_preference == "dalle" and self.dalle.is_configured():
            provider_name = "dalle"
            raw_bytes, mime, cost = self.dalle.generate(working_req, w, h)
        elif request.provider_preference == "together_flux" and self.together_flux.is_configured():
            provider_name = "together_flux"
            raw_bytes, mime, cost = self.together_flux.generate(working_req, w, h)
        else:
            # Default zero-token provider with aesthetic fallback
            provider_name = "public_ai"
            raw_bytes, mime, cost = self.public_ai.generate(working_req, w, h)

        # 3. Composite Typography & Branding if requested
        out_p = output_png_path or str(settings.content_dir / f"post_{abs(hash(request.prompt)) % 100000}.png")

        final_path = self.compositor.composite_social_post(
            base_image_bytes=raw_bytes,
            format_type=request.format_type,
            headline_text=request.headline_text,
            subheading_text=request.subheading_text,
            badge_text=request.badge_text,
            author_handle=request.author_handle,
            author_name=request.author_name,
            output_png_path=out_p
        )

        return SocialImageResponse(
            image_path=str(final_path),
            width=w,
            height=h,
            format_type=request.format_type,
            prompt_used=expanded_prompt,
            provider=provider_name,
            cost_usd=cost
        )
