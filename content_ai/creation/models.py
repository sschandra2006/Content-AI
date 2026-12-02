"""
Data Schemas for Multi-Format Video Creation.
"""
from enum import Enum
from typing import List, Optional, Dict, Any, Tuple
from pydantic import BaseModel, Field


class VisualFormatType(str, Enum):
    HUMAN_EDUCATIONAL = "human_educational"       # Master Prompt: Yellow hooks, kinetic pills, safe overlays
    CODE_VELOCITY = "code_velocity"               # Monospace, code diffs, terminal typing
    METRIC_EXPLAINER = "metric_explainer"         # KPI rolling counters, charts, callouts
    SAAS_FEATURE_BLITZ = "saas_feature_blitz"     # Screen pans, isometric UI popouts
    DOCUMENTARY_BROLL = "documentary_broll"       # Paper tear, collage, archival zooms
    SPLIT_COMPARISON = "split_comparison"         # 50/50 vertical or top-bottom reaction
    TWEET_AURA = "tweet_aura"                     # 3-tier Twitter card with verified badge


class PillStyleSpec(BaseModel):
    fill_color: str = Field(default="#FFDE00", description="Hex fill color for rounded pill")
    text_color: str = Field(default="#111827", description="Hex contrast font color")
    corner_radius: int = Field(default=40, description="Corner rounding radius in pixels")
    padding_x: int = Field(default=40, description="Horizontal text padding in pixels")
    padding_y: int = Field(default=16, description="Vertical text padding in pixels")
    font_size: int = Field(default=46, description="Font point size")
    font_family: str = Field(default="Inter", description="Font family name")
    drop_shadow: bool = Field(default=True, description="Whether to render subtle 12% ambient shadow")
    border_color: Optional[str] = None
    border_width: int = 0


class OverlaySpec(BaseModel):
    type: str = Field(..., description="safe_zone_box, danger_zone, dashed_line, highlight_band, custom")
    color: str = Field(default="#22C55E", description="Hex color value")
    opacity: float = Field(default=0.22, description="Alpha transparency (0.0 to 1.0)")
    bounding_box: List[int] = Field(..., description="[x, y, width, height] in 1080x1920 space")
    start_time: float
    end_time: float
    fade_duration: float = Field(default=0.25, description="Alpha crossfade in/out duration in seconds")
    style: str = Field(default="solid", description="solid, dashed, or pill")
    border_width: int = 0
    border_color: Optional[str] = None


class KineticWordToken(BaseModel):
    word: str
    start: float
    end: float
    confidence: float = 1.0
    acoustic_stress: float = 0.5
    is_highlighted: bool = False
    custom_pill: Optional[PillStyleSpec] = None


class TweetCardMetadata(BaseModel):
    display_name: str = Field(default="Ss chandra", description="Author display name")
    handle: str = Field(default="@sschandra1509", description="Twitter / X account handle")
    avatar_path: Optional[str] = None
    hook_line_1: str = Field(default="The entry of", description="First line of viral hook")
    hook_line_2: str = Field(default="John smith was aura ♾️", description="Second line of viral hook")
    timestamp: str = Field(default="12:00 PM · May 1, 2025")
    retweets_count: str = "315"
    quote_tweets_count: str = "124"
    likes_count: str = "1.4K"


class VideoProjectIR(BaseModel):
    schema_version: str = "1.2.0"
    project_id: str
    format_type: VisualFormatType = VisualFormatType.HUMAN_EDUCATIONAL
    aspect_ratio: str = "9:16"
    duration: float = 29.7
    fps: int = 30
    title_hook: Optional[str] = None
    title_pill_style: PillStyleSpec = Field(default_factory=PillStyleSpec)
    word_tokens: List[KineticWordToken] = Field(default_factory=list)
    overlays: List[OverlaySpec] = Field(default_factory=list)
    face_exclusion_zone: Optional[List[int]] = None
    punch_in_cues: List[Dict[str, Any]] = Field(default_factory=list)
    audio_mastering: Dict[str, Any] = Field(default_factory=lambda: {
        "target_lufs": -14.0,
        "true_peak": -1.0,
        "high_pass_hz": 80.0
    })
