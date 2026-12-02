"""
Universal AI Sound Effects Engine for ContentAI.
Exposes all 10 independent modules plus the unified UniversalSoundEngine pipeline.
"""
from content_ai.sfx_engine.models import (
    AudioLayer,
    AudioQualityReport,
    DetectedAction,
    ExtractedSFXEvent,
    RelevanceBreakdown,
    SFXMetadata,
    SFXRecommendation,
    SceneDescription,
    TimelinePlacement,
)
from content_ai.sfx_engine.asset_manager import SFXAssetManager
from content_ai.sfx_engine.extractor import SFXExtractionEngine
from content_ai.sfx_engine.classifier import SFXClassificationEngine
from content_ai.sfx_engine.scene_understanding import SceneUnderstandingEngine
from content_ai.sfx_engine.action_detector import ActionDetectionEngine
from content_ai.sfx_engine.recommender import SFXRecommendationEngine
from content_ai.sfx_engine.transition_engine import TransitionSoundEngine
from content_ai.sfx_engine.timeline_sync import TimelineSynchronizationEngine
from content_ai.sfx_engine.mixer import AudioMixingEngine
from content_ai.sfx_engine.qc import AudioQualityControlEngine
from content_ai.sfx_engine.pipeline import UniversalSoundEngine

__all__ = [
    "AudioLayer",
    "AudioQualityReport",
    "DetectedAction",
    "ExtractedSFXEvent",
    "RelevanceBreakdown",
    "SFXMetadata",
    "SFXRecommendation",
    "SceneDescription",
    "TimelinePlacement",
    "SFXAssetManager",
    "SFXExtractionEngine",
    "SFXClassificationEngine",
    "SceneUnderstandingEngine",
    "ActionDetectionEngine",
    "SFXRecommendationEngine",
    "TransitionSoundEngine",
    "TimelineSynchronizationEngine",
    "AudioMixingEngine",
    "AudioQualityControlEngine",
    "UniversalSoundEngine",
]
