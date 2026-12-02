"""
Subprocess & Rendering Adapter for ContentAI Motion Graphics Studio.
Executes high-speed deterministic 9:16 vertical video rendering
via FFmpeg, Pillow anti-aliased assets, and libass kinetic typography.
"""
import json
import logging
import os
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional

from content_ai.creation.pills import VectorPillRenderer
from content_ai.creation.captions import KineticCaptionEngine
from content_ai.creation.models import PillStyleSpec, KineticWordToken
from content_ai.motion.sound_designer import SoundDesigner

logger = logging.getLogger(__name__)


class MotionSubprocessAdapter:
    """Manages high-speed deterministic video rendering for motion projects."""

    def __init__(self):
        self.sound_designer = SoundDesigner()

    def is_ffmpeg_available(self) -> bool:
        """Checks if FFmpeg binary is accessible."""
        return shutil.which("ffmpeg") is not None

    def render_project(
        self,
        project_ir: Dict[str, Any],
        output_path: str,
        source_footage: Optional[str] = None,
        fps: int = 30
    ) -> str:
        """
        Renders a MotionProjectIR specification directly to a 9:16 MP4 video file.
        """
        out_file = Path(output_path).resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"

        settings = project_ir.get("settings", {})
        duration = float(settings.get("duration", 18.0))
        w = int(settings.get("width", 1080))
        h = int(settings.get("height", 1920))
        bg = settings.get("backgroundColor", "#090D16").replace("#", "0x")

        # 1. Generate base video background (or trim source footage)
        temp_dir = out_file.parent / f"tmp_render_{out_file.stem}"
        temp_dir.mkdir(parents=True, exist_ok=True)
        base_video = temp_dir / "base.mp4"

        try:
            if source_footage and os.path.exists(source_footage):
                cmd_base = [
                    ffmpeg_bin, "-y",
                    "-i", source_footage,
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-t", str(duration),
                    "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                    "-c:a", "aac",
                    "-shortest",
                    str(base_video)
                ]
            else:
                cmd_base = [
                    ffmpeg_bin, "-y",
                    "-f", "lavfi", "-i", f"color=c={bg}:s={w}x{h}:d={duration}:r={fps}",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                    "-c:a", "aac",
                    "-pix_fmt", "yuv420p",
                    "-shortest",
                    str(base_video)
                ]

            subprocess.run(cmd_base, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)

            # 2. Render Title Hook Pill from Scene 1
            scenes = project_ir.get("scenes", [])
            hook_text = project_ir.get("title", "STOP SCROLLING")
            if scenes and scenes[0].get("layers"):
                for lay in scenes[0]["layers"]:
                    if lay.get("type") == "pill" and lay.get("content"):
                        hook_text = lay["content"]
                        break

            hook_pill_png = temp_dir / "hook_pill.png"
            VectorPillRenderer.render_pill_image(
                text=hook_text,
                style=PillStyleSpec(bg_color_hex="#FFDF00", text_color_hex="#111827", corner_radius=40),
                output_png_path=str(hook_pill_png)
            )

            # 3. Generate Kinetic Captions (.ass) from scene texts
            words_script = []
            for sc in scenes:
                for lay in sc.get("layers", []):
                    if lay.get("type") == "text" and lay.get("content"):
                        words_script.append(lay["content"])

            full_script = " ".join(words_script) if words_script else "Never place text outside safe zones in short form reels"
            tokens = KineticCaptionEngine.create_synthetic_tokens_from_text(
                script_text=full_script,
                total_duration=duration,
                start_offset=1.5
            )
            ass_file = temp_dir / "kinetic_captions.ass"
            KineticCaptionEngine.generate_ass(tokens, str(ass_file))

            # 4. Composite Pill and Burn ASS Subtitles via FFmpeg
            hook_dur = scenes[0].get("duration", 2.2) if scenes else 2.2
            comp_video = temp_dir / "comp.mp4"

            # Overlay filter: fade in/out hook pill at y=260
            filtergraph = (
                f"[1:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={hook_dur - 0.25}:d=0.25:alpha=1[pill];"
                f"[0:v][pill]overlay=x=(W-w)/2:y=260:enable='between(t,0,{hook_dur})'[vid_pill];"
                f"[vid_pill]subtitles=filename='kinetic_captions.ass'[vfinal]"
            )

            cmd_comp = [
                ffmpeg_bin, "-y",
                "-i", str(base_video),
                "-i", str(hook_pill_png),
                "-filter_complex", filtergraph,
                "-map", "[vfinal]",
                "-map", "0:a?",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                "-c:a", "copy",
                "-pix_fmt", "yuv420p",
                "-t", str(duration),
                str(comp_video)
            ]
            # Run in temp_dir to avoid Windows path colon issue in libass
            subprocess.run(cmd_comp, cwd=str(temp_dir), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)

            # 5. Master Tri-Tier Audio with SoundDesigner
            sfx_cues = self.sound_designer.extract_sfx_cues_from_project(project_ir)
            music_path = project_ir.get("audio", {}).get("music_path")

            self.sound_designer.master_audio_track(
                video_path=str(comp_video),
                voiceover_path=None,
                music_path=music_path,
                sfx_cues=sfx_cues,
                output_path=str(out_file)
            )

            return str(out_file)

        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
