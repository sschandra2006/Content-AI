"""
Data Models for Multi-Slide Social Media Carousels in ContentAI.
Supports Instagram Carousels (1:1 & 4:5) and LinkedIn PDF document decks.
"""
from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class CarouselAspectRatio(str, Enum):
    SQUARE_1_1 = "1:1"        # 1080x1080
    PORTRAIT_4_5 = "4:5"      # 1080x1350


class SlideArchetype(str, Enum):
    COVER = "cover"
    PROBLEM = "problem"
    STEP_BREAKDOWN = "step_breakdown"
    COMPARISON = "comparison"
    SUMMARY = "summary"
    OUTRO_CTA = "outro_cta"


class CarouselTheme(BaseModel):
    name: str = "obsidian_gold"
    bg_color: str = "#090D16"
    card_bg: str = "#131B2E"
    primary_accent: str = "#FFDF00"   # Yellow hook accent
    secondary_accent: str = "#22C55E" # Green success accent
    text_primary: str = "#FFFFFF"
    text_secondary: str = "#94A3B8"
    font_family: str = "Inter"


class CarouselSlideSpec(BaseModel):
    slide_number: int
    archetype: SlideArchetype = SlideArchetype.STEP_BREAKDOWN
    tag_badge: Optional[str] = None          # e.g. "STEP 01", "THE PROBLEM"
    headline: str
    body_text: Optional[str] = None
    bullet_points: List[str] = Field(default_factory=list)
    callout_box: Optional[str] = None
    author_handle: Optional[str] = None
    show_swipe_indicator: bool = True


class CarouselProjectIR(BaseModel):
    id: str
    topic: str
    aspect_ratio: CarouselAspectRatio = CarouselAspectRatio.PORTRAIT_4_5
    theme: CarouselTheme = Field(default_factory=CarouselTheme)
    author_handle: str = "@creator"
    author_name: str = "Creator"
    slides: List[CarouselSlideSpec] = Field(default_factory=list)
