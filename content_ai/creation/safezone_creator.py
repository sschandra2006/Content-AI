"""
Educational Talking-Head Reel Compositor for ContentAI.
Replicates the Educational Creator Tutorial Reel specified in the Master Prompt:
- 1080x1920 (9:16) vertical composition
- Primary speaker as central focus with digital punch-in zoompan
- Word-by-word animated captions with yellow rounded highlight pills
- Prominent upper yellow rounded title hook with smooth pop-in timing
- 4 Color-coded educational screen overlays:
  1. Green translucent safe-zone box overlay (0x22C55E @ 0.22)
  2. Red translucent interface danger-zone overlays (0xEF4444 @ 0.25)
  3. White dashed horizontal guide lines (y = 220 & y = 1560)
  4. Yellow translucent horizontal highlight band (y = 820 to 980)
- Proportional 9-phase sequence adapting to any source duration
- Strict safe-zone clearances (no interference with Instagram/TikTok controls)
- Audio normalization to -14 LUFS
"""
from pathlib import Path
from typing import List, Dict, Any, Optional
import subprocess
import logging
import tempfile
import os
import shutil

from content_ai.creation.pills import VectorPillRenderer
from content_ai.creation.captions import KineticCaptionEngine
from content_ai.creation.overlays import ProceduralOverlayCompositor
from content_ai.creation.scrubber import ScreenRecordingScrubber
from content_ai.creation.models import KineticWordToken, PillStyleSpec

logger = logging.getLogger(__name__)


def check_nvenc_available() -> bool:
    try:
        cmd = ["ffmpeg", "-f", "lavfi", "-i", "nullsrc=s=64x64:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return res.returncode == 0
    except Exception:
        return False


class SafeZoneTutorialCompositor:
    """Renders high-retention educational safe-zone reels with kinetic captions and overlays."""

    def __init__(self, use_nvenc: Optional[bool] = None):
        if use_nvenc is None:
            self.use_nvenc = check_nvenc_available()
        else:
            self.use_nvenc = use_nvenc and check_nvenc_available()
        self.scrubber = ScreenRecordingScrubber(use_nvenc=self.use_nvenc)

    def render_safezone_reel(
        self,
        speaker_video_path: str,
        output_mp4_path: str,
        title_hook: str = "SAFE ZONE SECRET",
        duration: Optional[float] = None,
        word_segments: Optional[List[Dict[str, Any]]] = None,
        scrub_ui: bool = True
    ) -> str:
        out_path = Path(output_mp4_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        in_path = Path(speaker_video_path).resolve()

        if not in_path.exists():
            raise FileNotFoundError(f"Source video not found: {in_path}")

        probe = self.scrubber.probe_video(str(in_path))
        src_dur = probe.get("duration", 0.0)
        eff_duration = duration if (duration and duration > 0) else (src_dur if src_dur > 0 else 29.7)

        temp_dir = Path(tempfile.mkdtemp(prefix="contentai_safezone_"))

        try:
            scrubbed_video = str(temp_dir / "scrubbed_base.mp4")
            if scrub_ui:
                self.scrubber.scrub_and_reframe(
                    input_video_path=str(in_path),
                    output_video_path=scrubbed_video,
                    strip_status_bar=True
                )
            else:
                scrubbed_video = str(in_path)

            if word_segments:
                tokens = [
                    KineticWordToken(
                        word=str(s.get("word") or s.get("text", "")).strip(),
                        start=float(s.get("start", 0.0)),
                        end=float(s.get("end", 1.0)),
                        confidence=float(s.get("confidence", 1.0)),
                        is_highlighted=bool(s.get("is_highlighted", False))
                    )
                    for s in word_segments
                ]
            else:
                tokens = KineticCaptionEngine.create_synthetic_tokens_from_text(
                    script_text="NEVER place captions outside safe zones follow the rule for viral retention",
                    total_duration=eff_duration
                )

            ass_path = str(temp_dir / "kinetic_captions.ass")
            KineticCaptionEngine.generate_ass(tokens, ass_path)

            title_pill_path = str(temp_dir / "title_pill.png")
            VectorPillRenderer.render_pill_image(
                text=title_hook,
                style=PillStyleSpec(fill_color="#FFDE00", text_color="#111827", corner_radius=44, font_size=46),
                output_png_path=title_pill_path
            )

            green_plate_path = str(temp_dir / "overlay_green_box.png")
            ProceduralOverlayCompositor.render_green_safezone_plate(green_plate_path)

            red_plate_path = str(temp_dir / "overlay_red_danger.png")
            ProceduralOverlayCompositor.render_red_danger_plate(red_plate_path)

            dashed_plate_path = str(temp_dir / "overlay_dashed_lines.png")
            ProceduralOverlayCompositor.render_dashed_guidelines_plate(dashed_plate_path)

            yellow_plate_path = str(temp_dir / "overlay_yellow_highlight.png")
            ProceduralOverlayCompositor.render_yellow_highlight_plate(yellow_plate_path)

            D = eff_duration
            t_p2_s, t_p2_e = round(0.10 * D, 2), round(0.24 * D, 2)
            t_p3_s, t_p3_e = round(0.22 * D, 2), round(0.38 * D, 2)
            t_p5_s, t_p5_e = round(0.50 * D, 2), round(0.64 * D, 2)
            t_p6_s, t_p6_e = round(0.62 * D, 2), round(0.74 * D, 2)
            t_p7_s, t_p7_e = round(0.72 * D, 2), round(0.84 * D, 2)
            t_p8_s, t_p8_e = round(0.82 * D, 2), round(0.92 * D, 2)
            t_p9_s = round(0.90 * D, 2)

            punch_cond = f"if(between(it,0.5,2.5)+between(it,{t_p9_s},{D}),1.18,1.0)"

            from PIL import Image
            t_img = Image.open(title_pill_path)
            tw, th = t_img.size
            tx = (1080 - tw) // 2
            ty = 260

            ff_ass = "kinetic_captions.ass"

            filtergraph = (
                f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[base_v];"
                f"[base_v]zoompan=z='{punch_cond}':d=1:x='iw/2-(iw/zoom/2)':y='ih*0.35-(ih/zoom*0.35)':s=1080x1920[zoomed_v];"
                f"[1:v]fade=t=in:st={t_p3_s}:d=0.25:alpha=1,fade=t=out:st={t_p3_e-0.25}:d=0.25:alpha=1[green_faded];"
                f"[zoomed_v][green_faded]overlay=0:0:enable='between(t,{t_p3_s},{t_p3_e})'[with_green];"
                f"[2:v]fade=t=in:st={t_p5_s}:d=0.25:alpha=1,fade=t=out:st={t_p5_e-0.25}:d=0.25:alpha=1[red_faded];"
                f"[with_green][red_faded]overlay=0:0:enable='between(t,{t_p5_s},{t_p5_e})'[with_red];"
                f"[3:v]fade=t=in:st={t_p6_s}:d=0.25:alpha=1,fade=t=out:st={t_p6_e-0.25}:d=0.25:alpha=1[dash_faded];"
                f"[with_red][dash_faded]overlay=0:0:enable='between(t,{t_p6_s},{t_p6_e})'[with_dashed];"
                f"[4:v]fade=t=in:st={t_p7_s}:d=0.25:alpha=1,fade=t=out:st={t_p7_e-0.25}:d=0.25:alpha=1[yel_faded];"
                f"[with_dashed][yel_faded]overlay=0:0:enable='between(t,{t_p7_s},{t_p7_e})'[with_highlight];"
                f"[5:v]fade=t=in:st={t_p2_s}:d=0.25:alpha=1,fade=t=out:st={t_p2_e-0.25}:d=0.25:alpha=1[title_faded1];"
                f"[with_highlight][title_faded1]overlay={tx}:{ty}:enable='between(t,{t_p2_s},{t_p2_e})'[with_title1];"
                f"[5:v]fade=t=in:st={t_p8_s}:d=0.25:alpha=1,fade=t=out:st={t_p8_e-0.25}:d=0.25:alpha=1[title_faded2];"
                f"[with_title1][title_faded2]overlay={tx}:{ty}:enable='between(t,{t_p8_s},{t_p8_e})'[with_titles];"
                f"[with_titles]subtitles=filename='{ff_ass}'[final_v]"
            )

            encoder = (
                ["-c:v", "h264_nvenc", "-preset", "p5", "-b:v", "5000k"]
                if self.use_nvenc
                else ["-c:v", "libx264", "-preset", "fast", "-crf", "18"]
            )

            cmd = [
                "ffmpeg", "-y",
                "-stream_loop", "-1", "-i", scrubbed_video,
                "-loop", "1", "-i", green_plate_path,
                "-loop", "1", "-i", red_plate_path,
                "-loop", "1", "-i", dashed_plate_path,
                "-loop", "1", "-i", yellow_plate_path,
                "-loop", "1", "-i", title_pill_path,
                "-filter_complex", filtergraph,
                "-map", "[final_v]",
                "-map", "0:a?",
                "-t", str(eff_duration),
                *encoder,
                "-c:a", "aac", "-b:a", "192k",
                "-af", "loudnorm=I=-14:TP=-1.0:LRA=7",
                str(out_path)
            ]

            logger.info(f"Rendering Educational Safe-Zone Tutorial Reel to {out_path}...")
            try:
                subprocess.run(cmd, check=True, capture_output=True, cwd=str(temp_dir))
            except subprocess.CalledProcessError as e:
                if self.use_nvenc:
                    logger.warning("NVENC safe-zone render failed, falling back to libx264...")
                    self.use_nvenc = False
                    return self.render_safezone_reel(speaker_video_path, output_mp4_path, title_hook, duration, word_segments, scrub_ui)
                raise RuntimeError(f"Safe-zone render failed: {e.stderr.decode('utf-8', errors='ignore')}") from e

        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

        return str(out_path)
