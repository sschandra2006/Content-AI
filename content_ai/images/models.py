"""
Data Models for Social Media Image Generation in ContentAI.
Defines post aspect ratios, dimensions, styling directives, and request/response IR.
"""
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class SocialPostFormat(str, Enum):
    FEED_SQUARE_1_1 = "1:1"        # Instagram & LinkedIn Square (1080x1080)
    FEED_PORTRAIT_4_5 = "4:5"      # Instagram Portrait Feed (1080x1350)
    STORY_REEL_9_16 = "9:16"       # Instagram Story, Reels Cover, TikTok (1080x1920)
    LANDSCAPE_16_9 = "16:9"        # Twitter/X Post, YouTube Thumbnail (1920x1080)
    BANNER_TWITTER = "3:1"         # Twitter/X Profile Header (1500x500)
    BANNER_LINKEDIN = "4:1"        # LinkedIn Company Banner (1584x396)


POST_DIMENSION_MAP: Dict[SocialPostFormat, tuple[int, int]] = {
    SocialPostFormat.FEED_SQUARE_1_1: (1080, 1080),
    SocialPostFormat.FEED_PORTRAIT_4_5: (1080, 1350),
    SocialPostFormat.STORY_REEL_9_16: (1080, 1920),
    SocialPostFormat.LANDSCAPE_16_9: (1920, 1080),
    SocialPostFormat.BANNER_TWITTER: (1500, 500),
    SocialPostFormat.BANNER_LINKEDIN: (1584, 396),
}


class SocialImageRequest(BaseModel):
    prompt: str = Field(..., description="Main visual prompt description")
    format_type: SocialPostFormat = Field(default=SocialPostFormat.FEED_PORTRAIT_4_5)
    style: str = Field(default="photorealistic", description="photorealistic, vector, minimalist, cyberpunk, 3d_render")
    headline_text: Optional[str] = Field(default=None, description="Overlay headline text")
    subheading_text: Optional[str] = Field(default=None, description="Overlay subtitle text")
    badge_text: Optional[str] = Field(default=None, description="Pill tag badge (e.g. 'NEW GUIDE', 'SECRET')")
    author_handle: Optional[str] = Field(default=None, description="Watermark author handle (e.g. '@creator')")
    author_name: Optional[str] = Field(default=None, description="Display name")
    provider_preference: Optional[str] = Field(default=None, description="public_ai, dalle, together_flux")
    seed: Optional[int] = Field(default=None)
    reserve_negative_space: bool = Field(default=True, description="Reserve clean upper area for typography")


class SocialImageResponse(BaseModel):
    image_path: str
    width: int
    height: int
    format_type: SocialPostFormat
    prompt_used: str
    provider: str
    cost_usd: float = 0.0
