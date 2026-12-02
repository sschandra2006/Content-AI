"""
Pydantic Schemas for Multi-Account Social Media Management.
"""
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import time


class SocialPlatform(str, Enum):
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    YOUTUBE_SHORTS = "youtube_shorts"
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    FACEBOOK = "facebook"
    THREADS = "threads"
    BLUESKY = "bluesky"


class AccountStatus(str, Enum):
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    RATE_LIMITED = "RATE_LIMITED"
    DISABLED = "DISABLED"
    PENDING_AUTH = "PENDING_AUTH"


class AccountCredentials(BaseModel):
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_expires_at: Optional[float] = None
    username: Optional[str] = None
    password: Optional[str] = None
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    session_data: Optional[Dict[str, Any]] = None
    custom_headers: Optional[Dict[str, str]] = None


class AccountProfile(BaseModel):
    id: str = Field(..., description="Unique account identifier (e.g., acc_ig_01)")
    platform: SocialPlatform = Field(..., description="Social network platform")
    handle: str = Field(..., description="Public handle / username (e.g., @tech_daily)")
    display_name: str = Field(default="", description="Human-readable channel or creator name")
    credentials: AccountCredentials = Field(default_factory=AccountCredentials, description="Account credentials")
    status: AccountStatus = Field(default=AccountStatus.ACTIVE, description="Current operational status")
    daily_post_limit: int = Field(default=5, description="Max allowed publications per 24 hours")
    posts_published_today: int = Field(default=0, description="Count of reels published today")
    last_post_time: Optional[float] = Field(default=None, description="Timestamp of most recent publication")
    rate_limit_reset_at: Optional[float] = Field(default=None, description="Timestamp when rate-limit restriction lifts")
    tags: List[str] = Field(default_factory=list, description="Categorization tags (e.g. ['tech', 'personal', 'b2b'])")
    created_at: str = Field(default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    last_health_check: Optional[str] = None

    def is_rate_limited(self) -> bool:
        if self.posts_published_today >= self.daily_post_limit:
            return True
        if self.status == AccountStatus.RATE_LIMITED:
            if self.rate_limit_reset_at and time.time() > self.rate_limit_reset_at:
                self.status = AccountStatus.ACTIVE
                self.rate_limit_reset_at = None
                return False
            return True
        return False
