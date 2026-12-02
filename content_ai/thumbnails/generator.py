"""
High-CTR Thumbnail & Reel Cover Generator for ContentAI.
Extracts high-energy video frames and composites high-contrast title hooks,
pill badges, and profile grid center-safe typography.
"""
from pathlib import Path
from typing import Optional
import shutil
import subprocess
import logging
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from content_ai.thumbnails.models import ThumbnailSpec, ThumbnailFormat
from config import settings

logger = logging.getLogger(__name__)


class ThumbnailGenerator:
    """Generates high-CTR video covers and thumbnails for Shorts and Reels."""

    @classmethod
    def _get_font(cls, size: int) -> ImageFont.ImageFont:
        candidates = [
            "Inter-Bold.ttf", "Montserrat-Bold.ttf", "Arial-Bold.ttf",
            "arialbd.ttf", "Arial.ttf", "DejaVuSans-Bold.ttf"
        ]
        for c in candidates:
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                continue
        return ImageFont.load_default()

    @classmethod
    def extract_frame_from_video(
        cls,
        video_path: str,
        timestamp_sec: float = 1.0,
        output_png_path: Optional[str] = None
    ) -> str:
        """Extracts a pristine uncompressed frame from a video file at the given timestamp."""
        in_p = Path(video_path).resolve()
        if not in_p.exists():
            raise FileNotFoundError(f"Video file not found: {in_p}")

        out_p = Path(output_png_path or (in_p.parent / f"frame_{int(timestamp_sec*100)}.png")).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"

        cmd = [
            ffmpeg_bin, "-y",
            "-ss", str(timestamp_sec),
            "-i", str(in_p),
            "-vframes", "1",
            "-q:v", "2",
            str(out_p)
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
        return str(out_p)

    @classmethod
    def generate_thumbnail(cls, spec: ThumbnailSpec) -> str:
        """Composites a viral high-CTR cover image matching the requested platform format."""
        w, h = (1080, 1920) if spec.format_type == ThumbnailFormat.REEL_COVER_9_16 else (
            (1920, 1080) if spec.format_type == ThumbnailFormat.YOUTUBE_THUMB_16_9 else (1080, 1350)
        )

        # 1. Acquire or generate base image
        if spec.video_path and Path(spec.video_path).exists():
            extracted_path = cls.extract_frame_from_video(spec.video_path, spec.timestamp_sec)
            base_img = Image.open(extracted_path).convert("RGBA")
        elif spec.background_image_path and Path(spec.background_image_path).exists():
            base_img = Image.open(spec.background_image_path).convert("RGBA")
        else:
            # Fallback luxury dark background
            base_img = Image.new("RGBA", (w, h), (9, 13, 22, 255))

        # Fit and crop
        img_ratio = base_img.width / base_img.height
        target_ratio = w / h
        if img_ratio > target_ratio:
            scale_h = h
            scale_w = int(scale_h * img_ratio)
        else:
            scale_w = w
            scale_h = int(scale_w / img_ratio)

        img_scaled = base_img.resize((scale_w, scale_h), Image.Resampling.LANCZOS)
        crop_x = (scale_w - w) // 2
        crop_y = (scale_h - h) // 2
        canvas = img_scaled.crop((crop_x, crop_y, crop_x + w, crop_y + h))

        # 2. Add subtle vignette and darkening for text contrast
        vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        v_draw = ImageDraw.Draw(vignette)
        # Top gradient
        for y in range(int(h * 0.45)):
            alpha = int(180 * (1 - (y / (h * 0.45)) ** 1.3))
            v_draw.line([(0, y), (w, y)], fill=(0, 0, 0, alpha))
        canvas = Image.alpha_composite(canvas, vignette)

        draw = ImageDraw.Draw(canvas)

        # 3. Safe Zone Placement (Crucial for Instagram profile grid centering)
        # For 9:16 reels, center the title around y = 520..800 so it's fully visible in 1:1 grid preview!
        cursor_y = int(h * 0.32) if spec.format_type == ThumbnailFormat.REEL_COVER_9_16 else int(h * 0.22)

        # Badge Pill
        if spec.badge_text:
            b_font = cls._get_font(28)
            b_text = spec.badge_text.upper().strip()
            bbox = b_font.getbbox(b_text)
            bw = (bbox[2] - bbox[0]) + 40
            bh = (bbox[3] - bbox[1]) + 20
            bx = (w - bw) // 2

            draw.rounded_rectangle([bx, cursor_y, bx + bw, cursor_y + bh], radius=16, fill=spec.accent_color_hex)
            draw.text((bx + 20, cursor_y + 8), b_text, font=b_font, fill="#111827")
            cursor_y += bh + 36

        # Bold Title Hook (High-Impact Yellow Pill or Solid Text)
        head_font = cls._get_font(64 if spec.format_type == ThumbnailFormat.REEL_COVER_9_16 else 72)
        words = spec.title_hook.upper().split()
        lines = []
        curr = []
        for word in words:
            curr.append(word)
            test_str = " ".join(curr)
            bbox = head_font.getbbox(test_str)
            if (bbox[2] - bbox[0]) > (w - 180):
                curr.pop()
                if curr:
                    lines.append(" ".join(curr))
                curr = [word]
        if curr:
            lines.append(" ".join(curr))

        for line in lines[:3]:
            bbox = head_font.getbbox(line)
            lw = bbox[2] - bbox[0]
            lh = bbox[3] - bbox[1]
            lx = (w - lw) // 2

            # Text shadow
            draw.text((lx + 3, cursor_y + 3), line, font=head_font, fill=(0, 0, 0, 220))
            # Text fill
            draw.text((lx, cursor_y), line, font=head_font, fill="#FFFFFF")
            cursor_y += lh + 36

        # Subtitle
        if spec.subtitle_text:
            sub_font = cls._get_font(36)
            sub_str = spec.subtitle_text.strip()
            s_bbox = sub_font.getbbox(sub_str)
            sw = s_bbox[2] - s_bbox[0]
            sx = (w - sw) // 2
            draw.text((sx + 2, cursor_y + 2), sub_str, font=sub_font, fill=(0, 0, 0, 200))
            draw.text((sx, cursor_y), sub_str, font=sub_font, fill=spec.accent_color_hex)

        out_file = Path(spec.output_png_path or (settings.staged_dir / f"thumb_{abs(hash(spec.title_hook)) % 100000}.png")).resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)
        canvas.convert("RGB").save(str(out_file), "PNG")
        return str(out_file)
