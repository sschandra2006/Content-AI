"""
Social Media Image Compositor for ContentAI.
Overlays high-impact headline typography, rounded pill badges,
author branding, and contrast drop-shadows onto synthesized images.
Supports 1:1, 4:5, 9:16, and 16:9 social media feed ergonomics.
"""
from pathlib import Path
from typing import Optional, Tuple
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from content_ai.images.models import SocialPostFormat, POST_DIMENSION_MAP


class SocialImageCompositor:
    """Overlays professional social graphics and typography onto background imagery."""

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
    def composite_social_post(
        cls,
        base_image_bytes: bytes,
        format_type: SocialPostFormat = SocialPostFormat.FEED_PORTRAIT_4_5,
        headline_text: Optional[str] = None,
        subheading_text: Optional[str] = None,
        badge_text: Optional[str] = None,
        author_handle: Optional[str] = None,
        author_name: Optional[str] = None,
        output_png_path: Optional[str] = None
    ) -> str:
        """
        Scales base image to exact platform dimensions and composites headline, badge, and author watermark.
        """
        target_w, target_h = POST_DIMENSION_MAP.get(format_type, (1080, 1350))

        # 1. Load and scale base image
        import io
        img = Image.open(io.BytesIO(base_image_bytes)).convert("RGBA")

        # Fit and center crop
        img_ratio = img.width / img.height
        target_ratio = target_w / target_h

        if img_ratio > target_ratio:
            scale_h = target_h
            scale_w = int(scale_h * img_ratio)
        else:
            scale_w = target_w
            scale_h = int(scale_w / img_ratio)

        img_scaled = img.resize((scale_w, scale_h), Image.Resampling.LANCZOS)
        crop_x = (scale_w - target_w) // 2
        crop_y = (scale_h - target_h) // 2
        canvas = img_scaled.crop((crop_x, crop_y, crop_x + target_w, crop_y + target_h))

        # 2. Add subtle dark gradient scrim on top region for typography legibility
        if headline_text or badge_text:
            scrim = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
            scrim_draw = ImageDraw.Draw(scrim)
            scrim_h = int(target_h * 0.45)
            for y in range(scrim_h):
                alpha = int(140 * (1 - (y / scrim_h) ** 1.5))
                scrim_draw.line([(0, y), (target_w, y)], fill=(0, 0, 0, alpha))
            canvas = Image.alpha_composite(canvas, scrim)

        draw = ImageDraw.Draw(canvas)
        cursor_y = 90

        # 3. Render Pill Badge (e.g. "NEW GUIDE", "TUTORIAL")
        if badge_text:
            badge_font = cls._get_font(26)
            b_text = badge_text.upper().strip()
            bbox = badge_font.getbbox(b_text)
            bw = (bbox[2] - bbox[0]) + 36
            bh = (bbox[3] - bbox[1]) + 20
            bx = 80

            # Yellow pill background
            draw.rounded_rectangle([bx, cursor_y, bx + bw, cursor_y + bh], radius=16, fill="#FFDF00")
            draw.text((bx + 18, cursor_y + 8), b_text, font=badge_font, fill="#111827")
            cursor_y += bh + 36

        # 4. Render Bold Headline Text
        if headline_text:
            head_font = cls._get_font(56)
            words = headline_text.strip().split()
            lines = []
            curr_line = []
            for w in words:
                curr_line.append(w)
                test_str = " ".join(curr_line)
                bbox = head_font.getbbox(test_str)
                if (bbox[2] - bbox[0]) > (target_w - 160):
                    curr_line.pop()
                    if curr_line:
                        lines.append(" ".join(curr_line))
                    curr_line = [w]
            if curr_line:
                lines.append(" ".join(curr_line))

            for line in lines[:4]:
                # Text drop shadow
                draw.text((82, cursor_y + 2), line, font=head_font, fill=(0, 0, 0, 180))
                # Text fill
                draw.text((80, cursor_y), line, font=head_font, fill="#FFFFFF")
                cursor_y += 72

        # 5. Render Subheading
        if subheading_text:
            sub_font = cls._get_font(32)
            cursor_y += 12
            draw.text((82, cursor_y + 2), subheading_text, font=sub_font, fill=(0, 0, 0, 160))
            draw.text((80, cursor_y), subheading_text, font=sub_font, fill="#94A3B8")

        # 6. Author Watermark in bottom corner
        if author_handle:
            auth_font = cls._get_font(28)
            clean_handle = author_handle if author_handle.startswith("@") else f"@{author_handle}"
            auth_str = f"{author_name} • {clean_handle}" if author_name else clean_handle

            ay = target_h - 90
            # Subtle pill plate for author
            auth_bbox = auth_font.getbbox(auth_str)
            abw = (auth_bbox[2] - auth_bbox[0]) + 32
            abh = (auth_bbox[3] - auth_bbox[1]) + 18
            draw.rounded_rectangle([70, ay - 6, 70 + abw, ay - 6 + abh], radius=12, fill=(15, 23, 42, 190))
            draw.text((86, ay), auth_str, font=auth_font, fill="#F8FAFC")

        out_file = Path(output_png_path or "social_post.png").resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)
        canvas.convert("RGB").save(str(out_file), "PNG")
        return str(out_file)
