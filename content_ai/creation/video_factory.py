"""
Universal Multi-Format Hardware Video Factory.
Orchestrates high-speed NVENC/libx264 video rendering across all 7 format archetypes.
"""
from pathlib import Path
from typing import Dict, Any, Optional, List, Union
import logging

from content_ai.creation.models import VisualFormatType, TweetCardMetadata
from content_ai.creation.safezone_creator import SafeZoneTutorialCompositor, check_nvenc_available
from content_ai.creation.tweet_reel import TweetReelCompositor
from content_ai.creative.onetake_cutter import OneTakeCutter
from content_ai.creative.collage_broll import CollageBRollGenerator
from content_ai.motion.film_stylist import FilmStyleEngine

logger = logging.getLogger(__name__)


class UniversalVideoFactory:
    """Master multi-format rendering engine dispatching across format compositors."""

    def __init__(self, use_nvenc: Optional[bool] = None):
        if use_nvenc is None:
            self.use_nvenc = check_nvenc_available()
        else:
            self.use_nvenc = use_nvenc and check_nvenc_available()

        self.human_compositor = SafeZoneTutorialCompositor(use_nvenc=self.use_nvenc)
        self.tweet_compositor = TweetReelCompositor(use_nvenc=self.use_nvenc)
        self._motion_engine = None
        self.onetake = OneTakeCutter()
        self.collage = CollageBRollGenerator()
        self.film_stylist = FilmStyleEngine

    @property
    def motion_engine(self):
        if self._motion_engine is None:
            from content_ai.motion.engine import SocialMotionEngine
            self._motion_engine = SocialMotionEngine()
        return self._motion_engine

    def render_reel(
        self,
        format_type: Union[VisualFormatType, str],
        source_video_path: str,
        output_mp4_path: str,
        title_hook: Optional[str] = None,
        duration: Optional[float] = None,
        word_segments: Optional[List[Dict[str, Any]]] = None,
        music_track_path: Optional[str] = None,
        data_payload: Optional[Dict[str, Any]] = None
    ) -> str:
        fmt = format_type if isinstance(format_type, VisualFormatType) else VisualFormatType(format_type)
        payload = data_payload or {}

        if fmt == VisualFormatType.HUMAN_EDUCATIONAL:
            return self.human_compositor.render_safezone_reel(
                speaker_video_path=source_video_path,
                output_mp4_path=output_mp4_path,
                title_hook=title_hook or "SAFE ZONE SECRET",
                duration=duration,
                word_segments=word_segments
            )

        elif fmt == VisualFormatType.TWEET_AURA:
            meta = payload.get("tweet_meta") or TweetCardMetadata(
                hook_line_1=title_hook or "The entry of",
                hook_line_2="John smith was aura ♾️"
            )
            music = music_track_path or source_video_path
            return self.tweet_compositor.render_reel(
                video_clip_path=source_video_path,
                music_track_path=music,
                tweet_meta=meta,
                output_mp4_path=output_mp4_path,
                duration=duration or 29.7
            )

        elif fmt == VisualFormatType.CODE_VELOCITY:
            code_title = title_hook or "$ content-ai compile --prod"
            return self.human_compositor.render_safezone_reel(
                speaker_video_path=source_video_path,
                output_mp4_path=output_mp4_path,
                title_hook=code_title,
                duration=duration,
                word_segments=word_segments
            )

        elif fmt == VisualFormatType.METRIC_EXPLAINER:
            metric_title = title_hook or "REVENUE METRIC: +340% ARR"
            return self.human_compositor.render_safezone_reel(
                speaker_video_path=source_video_path,
                output_mp4_path=output_mp4_path,
                title_hook=metric_title,
                duration=duration,
                word_segments=word_segments
            )

        else:
            return self.human_compositor.render_safezone_reel(
                speaker_video_path=source_video_path,
                output_mp4_path=output_mp4_path,
                title_hook=title_hook or fmt.value.replace("_", " ").upper(),
                duration=duration,
                word_segments=word_segments
            )

    def render_direct_response_reel(
        self,
        brief: str,
        output_mp4_path: str,
        source_footage: Optional[str] = None,
        duration: float = 18.0,
        film_style: Optional[str] = None,
        music_path: Optional[str] = None,
        apply_onetake_jumpcut: bool = False
    ) -> Dict[str, Any]:
        """Plans and renders an algorithmic 5-phase direct-response reel using SocialMotionEngine."""
        return self.motion_engine.generate_social_reel(
            brief=brief,
            output_mp4_path=output_mp4_path,
            source_footage=source_footage,
            duration=duration,
            film_style=film_style,
            music_path=music_path,
            apply_onetake_jumpcut=apply_onetake_jumpcut
        )

    def jumpcut_and_punch_in(
        self,
        input_video_path: str,
        output_mp4_path: str,
        silence_thresh_sec: float = 0.28
    ) -> str:
        """Removes dead air (>0.28s) and injects alternating 1.0x / 1.20x camera punch-ins."""
        return self.onetake.process_talking_head(
            input_video=input_video_path,
            output_video=output_mp4_path,
            silence_thresh_sec=silence_thresh_sec
        )

    def render_bento_mosaic(
        self,
        clips: List[str],
        output_mp4_path: str,
        duration: float = 4.0,
        background_hex: str = "0x090D16"
    ) -> str:
        """Assembles 2 to 4 video clips into a synchronized 9:16 Bento Box mosaic."""
        return self.collage.render_bento_mosaic(
            clips=clips,
            output_path=output_mp4_path,
            duration=duration,
            background_hex=background_hex
        )

    def apply_cinematic_grade(
        self,
        input_video_path: str,
        output_mp4_path: str,
        style_name: str = "aura_obsidian"
    ) -> str:
        """Applies zero-token cinematic LUT color grading to video."""
        return self.film_stylist.apply_grade_to_video(
            input_video_path=input_video_path,
            output_video_path=output_mp4_path,
            style_name=style_name
        )

    def enhance_video_audio(
        self,
        input_video_path: str,
        output_mp4_path: str,
        storyboard_path: Optional[str] = None,
        music_path: Optional[str] = None,
        manual_overrides: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Enhance any rendered video's sound design without modifying visual frames."""
        return self.motion_engine.sound_designer.enhance_video_with_engine(
            video_path=input_video_path,
            output_path=output_mp4_path,
            storyboard_path=storyboard_path,
            music_path=music_path,
            manual_overrides=manual_overrides,
        )
