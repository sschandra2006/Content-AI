"""
Master Social Motion Graphics & Video Directing Engine for ContentAI.
Orchestrates multimodal footage auditing, 5-phase direct-response planning,
OneTake dead-air jump cutting, 9:16 safe-zone subject tracking,
cinematic color grading, tri-tier Foley sound design, and deterministic rendering.
"""
import logging
from pathlib import Path
from typing import Optional, Dict, Any, Union, List

from content_ai.motion.models import MotionProjectIR, FootageAuditReport, AdCriticResult
from content_ai.motion.ad_director import AdDirectorAgent
from content_ai.motion.ad_critic import AdCriticAgent
from content_ai.motion.footage_auditor import FootageAuditor
from content_ai.motion.smart_reframer import SmartReframer
from content_ai.motion.sound_designer import SoundDesigner
from content_ai.motion.adapter import MotionSubprocessAdapter
from content_ai.motion.film_stylist import FilmStyleEngine
from content_ai.motion.shotcraft import ShotcraftCatalog
from content_ai.motion.broll_cutaway import BRollCutawayEngine
from content_ai.motion.templates import MotionTemplateRegistry
from content_ai.creative.onetake_cutter import OneTakeCutter
from content_ai.creative.collage_broll import CollageBRollGenerator
from content_ai.creative.timeline_export import NLETimelineExporter

logger = logging.getLogger(__name__)


class SocialMotionEngine:
    """Master generation engine for ContentAI Social Motion Graphics Studio."""

    def __init__(self):
        self.auditor = FootageAuditor()
        self.director = AdDirectorAgent()
        self.critic = AdCriticAgent()
        self.reframer = SmartReframer()
        self.sound_designer = SoundDesigner()
        self.adapter = MotionSubprocessAdapter()
        self.onetake = OneTakeCutter()
        self.collage = CollageBRollGenerator()
        self.film_stylist = FilmStyleEngine
        self.shotcraft = ShotcraftCatalog
        self.broll_cutaway = BRollCutawayEngine
        self.templates = MotionTemplateRegistry
        self.nle_exporter = NLETimelineExporter

    def generate_social_reel(
        self,
        brief: str,
        output_mp4_path: str,
        source_footage: Optional[Union[str, Path]] = None,
        duration: float = 18.0,
        aspect_ratio: str = "9:16",
        film_style: Optional[str] = None,
        music_path: Optional[str] = None,
        apply_onetake_jumpcut: bool = False,
        auto_correct_violations: bool = True,
        auto_sound_design: bool = False,
    ) -> Dict[str, Any]:
        """
        Executes the complete end-to-end ContentAI social video generation pipeline:
        1. Saliency footage audit (if footage provided)
        2. 5-Phase direct-response ad planning (<30s)
        3. Pre-flight retention audit & auto-correction
        4. OneTake dead-air jump cutting & punch-ins (if requested)
        5. Headless 9:16 video composition & rendering
        6. Cinematic color grading (if requested)
        7. Tri-tier Foley audio mastering
        """
        out_mp4 = Path(output_mp4_path).resolve()
        out_mp4.parent.mkdir(parents=True, exist_ok=True)

        # 1. Audit raw footage if supplied
        audit_report: Optional[FootageAuditReport] = None
        working_footage = str(source_footage) if source_footage else None

        if working_footage and Path(working_footage).exists():
            try:
                audit_report = self.auditor.audit_footage(working_footage)
                logger.info(f"Source footage audited: {len(audit_report.shots)} micro-shots identified.")
            except Exception as e:
                logger.warning(f"Footage audit skipped due to error: {e}")

            # Optional OneTake jump-cut pass to remove dead pauses
            if apply_onetake_jumpcut:
                cleaned_footage = out_mp4.parent / f"onetake_clean_{out_mp4.stem}.mp4"
                working_footage = self.onetake.process_talking_head(
                    input_video=working_footage,
                    output_video=str(cleaned_footage),
                    silence_thresh_sec=0.28
                )

        # 2. Plan high-converting ad timeline via AdDirectorAgent
        project_ir = self.director.build_creative_ad_plan(
            brief=brief,
            audit=audit_report,
            target_duration=duration,
            target_aspect=aspect_ratio
        )

        if music_path:
            project_ir.setdefault("audio", {})["music_path"] = str(music_path)

        # 3. Autonomous Pre-Flight Critic Gate
        audit_result = self.critic.audit_ad_timeline(project_ir)
        if not audit_result["passed"] and auto_correct_violations:
            logger.info("Pre-flight critic flagged violations. Applying automated remediation...")
            project_ir = self.critic.auto_correct_timeline(project_ir, audit_result)

        # 4. Render base composite video
        render_output = out_mp4
        if film_style:
            raw_composite = out_mp4.parent / f"ungraded_{out_mp4.name}"
        else:
            raw_composite = render_output

        rendered_path = self.adapter.render_project(
            project_ir=project_ir,
            output_path=str(raw_composite),
            source_footage=working_footage
        )

        # 5. Apply Cinematic Film Grading if requested
        if film_style:
            rendered_path = self.film_stylist.apply_grade_to_video(
                input_video_path=rendered_path,
                output_video_path=str(render_output),
                style_name=film_style
            )

        sfx_report = None
        if auto_sound_design:
            enhanced_out = out_mp4.parent / f"sfx_{out_mp4.name}"
            sfx_res = self.sound_designer.enhance_video_with_engine(
                video_path=str(rendered_path),
                output_path=str(enhanced_out),
                music_path=music_path,
            )
            rendered_path = sfx_res["output_video"]
            sfx_report = sfx_res["qc_report"]

        return {
            "status": "SUCCESS",
            "video_path": str(rendered_path),
            "project_ir": project_ir,
            "duration": project_ir["settings"]["duration"],
            "critic_audit": audit_result,
            "sfx_qc_report": sfx_report,
        }
