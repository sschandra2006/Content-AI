"""
Data Schemas for Review Gate and Staged Content.
"""
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import time


class ReelStatus(str, Enum):
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SCHEDULED = "SCHEDULED"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"


class StagedReelIR(BaseModel):
    id: str = Field(..., description="Unique staged reel or content identifier (e.g. reel_01, post_01)")
    title: str = Field(default="Untitled Content")
    content_type: str = Field(default="video_reel", description="video_reel, image_post, carousel")
    format_type: str = Field(default="human_educational")
    stack_score: float = Field(default=7.5, description="Kane 2x2 Effort-Era score (0-10)")
    video_path: str = Field(default="", description="Path to rendered MP4 video (if video_reel)")
    media_paths: List[str] = Field(default_factory=list, description="List of image/slide paths (for image or carousel)")
    pdf_path: Optional[str] = Field(default=None, description="Path to compiled carousel PDF for LinkedIn")
    thumbnail_path: Optional[str] = Field(default=None, description="Path to 1-frame JPG preview")
    duration_seconds: float = 29.7
    status: ReelStatus = Field(default=ReelStatus.PENDING_REVIEW)
    caption: str = Field(default="")
    hashtags: List[str] = Field(default_factory=list)
    target_platforms: List[str] = Field(default_factory=lambda: ["instagram", "tiktok", "youtube_shorts"])
    target_account_ids: List[str] = Field(default_factory=list)
    rejection_reason: Optional[str] = None
    created_at: str = Field(default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    published_at: Optional[str] = None


class BatchManifest(BaseModel):
    batch_id: str
    created_at: str = Field(default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    total_reels: int
    staging_directory: str
    reels: List[StagedReelIR] = Field(default_factory=list)
