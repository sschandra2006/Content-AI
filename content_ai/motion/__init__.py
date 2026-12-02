"""
Motion Graphics & Performance Ad Studio for ContentAI.
Provides direct-response video directing, footage auditing,
smart reframing, tri-tier Foley sound design, and 100+ cinematic LUT grades.
"""
from content_ai.motion.models import (
    MotionProjectIR, FootageAuditReport, ScoredMicroShot, DeadZone, AdCriticResult
)
from content_ai.motion.ad_director import AdDirectorAgent
from content_ai.motion.ad_critic import AdCriticAgent
from content_ai.motion.footage_auditor import FootageAuditor
from content_ai.motion.smart_reframer import SmartReframer
from content_ai.motion.sound_designer import SoundDesigner
from content_ai.motion.film_stylist import FilmStyleEngine
from content_ai.motion.shotcraft import ShotcraftCatalog
from content_ai.motion.broll_cutaway import BRollCutawayEngine
from content_ai.motion.templates import MotionTemplateRegistry
from content_ai.motion.adapter import MotionSubprocessAdapter
from content_ai.motion.engine import SocialMotionEngine
from content_ai.motion.spring_physics import SpringMotionEngine

__all__ = [
    "MotionProjectIR",
    "FootageAuditReport",
    "ScoredMicroShot",
    "DeadZone",
    "AdCriticResult",
    "AdDirectorAgent",
    "AdCriticAgent",
    "FootageAuditor",
    "SmartReframer",
    "SoundDesigner",
    "FilmStyleEngine",
    "ShotcraftCatalog",
    "BRollCutawayEngine",
    "MotionTemplateRegistry",
    "MotionSubprocessAdapter",
    "SocialMotionEngine",
    "SpringMotionEngine"
]
