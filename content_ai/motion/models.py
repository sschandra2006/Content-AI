"""
Data Models for ContentAI Motion Graphics Studio & Ad Directing.
Provides Pydantic schemas for project specifications, footage auditing,
micro-shot scoring, scene layers, and critic results.
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ScoredMicroShot(BaseModel):
    shot_id: str
    start_time: float
    end_time: float
    duration: float
    hook_score: int = Field(ge=1, le=10, description="Hook potential rating 1-10")
    climax_score: int = Field(ge=1, le=10, description="Climax impact rating 1-10")
    energy_level: str = "medium"  # high, medium, low
    subject_category: str = "talking_head"  # talking_head, product_demo, screen_recording, broll
    action_summary: str = ""
    focal_center_x: float = 0.5


class DeadZone(BaseModel):
    start_time: float
    end_time: float
    duration: float
    reason: str = "low_motion_energy"


class FootageAuditReport(BaseModel):
    video_path: str
    total_duration: float
    shots: List[ScoredMicroShot] = Field(default_factory=list)
    top_hook_candidates: List[ScoredMicroShot] = Field(default_factory=list)
    dead_zones: List[DeadZone] = Field(default_factory=list)
    detected_fps: float = 30.0
    detected_resolution: str = "1080x1920"


class LayerAnimation(BaseModel):
    property_name: str  # opacity, scale, translateY, translateX
    from_value: float
    to_value: float
    start_time: float
    duration: float
    easing: str = "cubic-bezier(0.16, 1, 0.3, 1)"


class FoleyCue(BaseModel):
    sound: str  # whoosh_slide, notification_ding, sub_impact_heavy, riser
    timestamp_sec: float
    volume: float = 0.8


class MotionLayer(BaseModel):
    id: str
    type: str  # text, video, image, pill, shape
    content: Optional[str] = None
    x: int = 0
    y: int = 0
    width: Optional[int] = None
    height: Optional[int] = None
    opacity: float = 1.0
    style: Dict[str, Any] = Field(default_factory=dict)
    animations: List[LayerAnimation] = Field(default_factory=list)


class MotionScene(BaseModel):
    id: str
    name: str
    start: float
    duration: float
    layers: List[MotionLayer] = Field(default_factory=list)
    foley_cues: List[FoleyCue] = Field(default_factory=list)
    transition_out: str = "cut"  # cut, fade, slide_left, zoom_out


class ProjectSettings(BaseModel):
    width: int = 1080
    height: int = 1920
    fps: int = 30
    aspectRatio: str = "9:16"
    duration: float = 18.0
    backgroundColor: str = "#090D16"


class MotionProjectIR(BaseModel):
    schemaVersion: str = "1.1.0"
    projectId: str
    title: str
    settings: ProjectSettings
    scenes: List[MotionScene] = Field(default_factory=list)
    audio: Dict[str, Any] = Field(default_factory=dict)


class AdCriticResult(BaseModel):
    passed: bool
    score: int
    violations: List[str] = Field(default_factory=list)
    remedies: List[str] = Field(default_factory=list)
