"""
Data Models for Social Media Thumbnails & Reel Covers in ContentAI.
"""
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class ThumbnailFormat(str, Enum):
    REEL_COVER_9_16 = "9:16"       # Instagram Reel Cover & YouTube Short (1080x1920)
    YOUTUBE_THUMB_16_9 = "16:9"    # Standard YouTube / Twitter Video Thumbnail (1920x1080)
    FEED_POST_4_5 = "4:5"          # Instagram Portrait Preview (1080x1350)


class ThumbnailSpec(BaseModel):
    video_path: Optional[str] = None
    background_image_path: Optional[str] = None
    timestamp_sec: float = 1.0
    title_hook: str
    subtitle_text: Optional[str] = None
    badge_text: Optional[str] = Field(default="MUST WATCH", description="Upper tag badge (e.g. 'NEW SECRET')")
    format_type: ThumbnailFormat = ThumbnailFormat.REEL_COVER_9_16
    output_png_path: Optional[str] = None
    accent_color_hex: str = "#FFDF00" # High-contrast yellow
