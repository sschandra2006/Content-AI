"""
Framed Letterbox Anime Edit Template Compositor for ContentAI.
Recreates the viral social media anime card layout:
- 1080x1920 pure vertical canvas
- Top player controls (pause, audio, options) in mobile safe zone
- Multi-colored kinetic hook headline (e.g. "Bro has no interest in the goddess 💀")
- Centered video card with sleek rounded corners (border-radius: 32px)
- In-clip high-contrast dialogue subtitles with black outline stroke
- Bottom buffer preserving platform UI (handles, audio, actions)
"""
from __future__ import annotations

import subprocess
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple, Union
from PIL import Image, ImageDraw, ImageFont

from config import settings


class AnimeFramedTemplateCompositor:
    """Composites raw anime video cuts into the viral framed card layout."""

    CANVAS_WIDTH = 1080
    CANVAS_HEIGHT = 1920

    # Default color palette for multi-colored hook words
    WORD_COLOR_PALETTE = {
        "red": (239, 68, 68),
        "white": (255, 255, 255),
        "yellow": (250, 204, 21),
        "purple": (168, 85, 247),
        "lavender": (192, 132, 252),
        "cyan": (56, 189, 248),
        "pink": (244, 114, 182),
        "green": (74, 222, 128),
        "orange": (251, 146, 60)
    }

    @classmethod
    def _get_font(cls, size: int, bold: bool = True) -> ImageFont.ImageFont:
        font_candidates = (
            ["arialbd.ttf", "segoeuib.ttf", "impact.ttf", "DejaVuSans-Bold.ttf"]
            if bold else ["arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"]
        )
        for fc in font_candidates:
            try:
                return ImageFont.truetype(fc, size)
            except Exception:
                continue
        return ImageFont.load_default()

    @classmethod
    def render_overlay_frame(
        cls,
        hook_lines: List[List[Tuple[str, str]]],
        card_rect: Tuple[int, int, int, int],
        output_png_path: str,
        dialogue_subtitle: Optional[str] = None
    ) -> str:
        """
        Renders the 1080x1920 RGBA template overlay:
        - Top controls icons
        - Multi-color hook headline
        - Rounded card outline border
        - Optional dialogue subtitle text
        """
        out_file = Path(output_png_path).resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)

        img = Image.new("RGBA", (cls.CANVAS_WIDTH, cls.CANVAS_HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # 1. Top Controls Icons (Pause, Audio, Options) at Y=140
        cls._draw_top_controls(draw, y=140)

        # 2. Draw Multi-Color Hook Headline (Y=210 to Y=380)
        font_hook = cls._get_font(52, bold=True)
        cur_y = 210

        for line in hook_lines:
            # Measure total line width to center it
            total_w = 0
            for word, _ in line:
                total_w += int(draw.textlength(word + " ", font=font_hook))

            start_x = (cls.CANVAS_WIDTH - total_w) // 2
            cur_x = start_x

            for word, color_name in line:
                rgb = cls.WORD_COLOR_PALETTE.get(color_name.lower(), (255, 255, 255))
                draw.text((cur_x, cur_y), word, fill=rgb + (255,), font=font_hook)
                cur_x += int(draw.textlength(word + " ", font=font_hook))

            cur_y += 68

        # 3. Draw Sleek Rounded Card Border
        x1, y1, x2, y2 = card_rect
        draw.rounded_rectangle(
            [x1, y1, x2, y2],
            radius=32,
            outline=(255, 255, 255, 45),  # Subtle translucent white border
            width=2
        )

        # 4. Optional In-Clip Dialogue Subtitle (Centered in lower third of card)
        if dialogue_subtitle:
            font_sub = cls._get_font(48, bold=True)
            sub_clean = dialogue_subtitle.upper()
            sub_w = int(draw.textlength(sub_clean, font=font_sub))
            sub_x = (cls.CANVAS_WIDTH - sub_w) // 2
            sub_y = y2 - 120

            # Draw thick black outline stroke
            stroke_w = 4
            for dx in range(-stroke_w, stroke_w + 1):
                for dy in range(-stroke_w, stroke_w + 1):
                    if dx != 0 or dy != 0:
                        draw.text((sub_x + dx, sub_y + dy), sub_clean, fill=(0, 0, 0, 255), font=font_sub)
            draw.text((sub_x, sub_y), sub_clean, fill=(255, 255, 255, 255), font=font_sub)

        img.save(str(out_file), "PNG")
        return str(out_file)

    @classmethod
    def _draw_top_controls(cls, draw: ImageDraw.ImageDraw, y: int = 140) -> None:
        """Renders subtle status bar playback icons."""
        # Pause bars (Left)
        draw.rounded_rectangle([120, y, 128, y + 26], radius=2, fill=(255, 255, 255, 220))
        draw.rounded_rectangle([134, y, 142, y + 26], radius=2, fill=(255, 255, 255, 220))

        # Audio Speaker with waves (Middle-left)
        draw.polygon([(220, y + 7), (228, y + 7), (238, y), (238, y + 26), (228, y + 19), (220, y + 19)], fill=(255, 255, 255, 220))
        draw.arc([234, y - 4, 254, y + 30], start=300, end=60, fill=(255, 255, 255, 220), width=3)
        draw.arc([230, y - 10, 262, y + 36], start=300, end=60, fill=(255, 255, 255, 220), width=3)

        # Three vertical dots (Right)
        dot_x = 950
        for dy in [y + 2, y + 12, y + 22]:
            draw.ellipse([dot_x, dy, dot_x + 5, dy + 5], fill=(255, 255, 255, 220))

    @classmethod
    def render_rounded_mask(
        cls,
        width: int,
        height: int,
        corner_radius: int = 32,
        output_png_path: Optional[str] = None
    ) -> str:
        """Renders an antialiased grayscale corner mask for FFmpeg masking."""
        out_file = Path(output_png_path or (settings.storage_dir / "content" / "rounded_mask.png")).resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)

        mask = Image.new("L", (width, height), 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([0, 0, width, height], radius=corner_radius, fill=255)
        mask.save(str(out_file), "PNG")
        return str(out_file)

    @classmethod
    def composite_anime_reel(
        cls,
        source_clip_path: str,
        output_mp4_path: str,
        hook_lines: Optional[List[List[Tuple[str, str]]]] = None,
        dialogue_subtitle: Optional[str] = None,
        duration: Optional[float] = None,
        card_width: int = 1000,
        card_height: int = 1000,
        center_y: int = 960
    ) -> Dict[str, Any]:
        """
        Surgically composites raw anime clip into the framed card layout.
        Uses pure FFmpeg filter_complex pipeline:
        1. Scales anime clip to card_width x card_height
        2. Applies antialiased rounded corner mask
        3. Overlays onto 1080x1920 black canvas at (card_x, card_y)
        4. Overlays top controls and multi-colored hook headline
        """
        import cv2

        src = Path(source_clip_path).resolve()
        out = Path(output_mp4_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        if not shutil.which("ffmpeg"):
            return {"status": "ERROR", "error": "FFmpeg not available in system PATH."}

        # Probe video duration if not explicitly supplied
        if duration is None:
            try:
                cap = cv2.VideoCapture(str(src))
                fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
                frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 30.0
                duration = round(max(0.5, frame_count / fps), 2)
                cap.release()
            except Exception:
                duration = 15.0

        # Calculate Card Coordinates
        card_x = (cls.CANVAS_WIDTH - card_width) // 2
        card_y = center_y - (card_height // 2)
        card_rect = (card_x, card_y, card_x + card_width, card_y + card_height)

        # Default sample hook matching the reference: "Bro has no interest in the goddess 💀"
        if not hook_lines:
            hook_lines = [
                [("Bro", "red"), ("has", "white"), ("no", "yellow"), ("interest", "white"), ("in", "lavender")],
                [("the", "cyan"), ("goddess", "pink"), ("💀", "white")]
            ]

        # 1. Render Overlay Plate PNG
        overlay_png = out.parent / f"{out.stem}_overlay.png"
        cls.render_overlay_frame(
            hook_lines=hook_lines,
            card_rect=card_rect,
            output_png_path=str(overlay_png),
            dialogue_subtitle=dialogue_subtitle
        )

        # 2. Render Rounded Alpha Mask PNG
        mask_png = out.parent / f"{out.stem}_mask.png"
        cls.render_rounded_mask(card_width, card_height, corner_radius=32, output_png_path=str(mask_png))

        # 3. Assemble FFmpeg filter graph
        filter_complex = (
            f"color=c=black:s={cls.CANVAS_WIDTH}x{cls.CANVAS_HEIGHT}:d={duration}[bg];"
            f"[0:v]scale={card_width}:{card_height}:force_original_aspect_ratio=increase,"
            f"crop={card_width}:{card_height}[scaled];"
            f"[scaled][1:v]alphamerge[masked];"
            f"[bg][masked]overlay={card_x}:{card_y}[with_card];"
            f"[with_card][2:v]overlay=0:0[final]"
        )

        cmd = [
            "ffmpeg", "-y",
            "-i", str(src),
            "-loop", "1", "-t", str(duration), "-i", str(mask_png),
            "-loop", "1", "-t", str(duration), "-i", str(overlay_png),
            "-filter_complex", filter_complex,
            "-map", "[final]",
            "-map", "0:a?",
            "-t", str(duration),
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "20",
            "-c:a", "aac",
            "-b:a", "192k",
            str(out)
        ]

        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if proc.returncode == 0 and out.exists():
                return {
                    "status": "SUCCESS",
                    "output_path": str(out),
                    "template": "framed_rounded_letterbox_card",
                    "card_rect": card_rect
                }
            return {"status": "ERROR", "error": proc.stderr[:600]}
        except Exception as err:
            return {"status": "ERROR", "error": str(err)}
