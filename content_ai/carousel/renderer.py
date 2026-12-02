"""
Multi-Slide Carousel Slide Renderer for ContentAI.
Renders high-conversion 1:1 and 4:5 social media carousel slides using Pillow,
bold typography, rounded Bento surface cards, and continuous swipe bridges.
"""
from pathlib import Path
from typing import Optional, List
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from content_ai.carousel.models import (
    CarouselSlideSpec, CarouselTheme, CarouselAspectRatio, SlideArchetype
)


class CarouselSlideRenderer:
    """Renders individual carousel slides to pixel-perfect RGBA PNGs."""

    @classmethod
    def _get_font(cls, size: int, bold: bool = True) -> ImageFont.ImageFont:
        candidates = [
            "Inter-Bold.ttf" if bold else "Inter-Regular.ttf",
            "Montserrat-Bold.ttf" if bold else "Montserrat-Regular.ttf",
            "Arial-Bold.ttf" if bold else "Arial.ttf",
            "arialbd.ttf" if bold else "arial.ttf",
            "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        ]
        for c in candidates:
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                continue
        return ImageFont.load_default()

    @classmethod
    def render_slide(
        cls,
        slide: CarouselSlideSpec,
        theme: CarouselTheme,
        aspect_ratio: CarouselAspectRatio = CarouselAspectRatio.PORTRAIT_4_5,
        total_slides: int = 5,
        output_png_path: Optional[str] = None
    ) -> str:
        """Renders an individual carousel slide to disk and returns its file path."""
        w = 1080
        h = 1080 if aspect_ratio == CarouselAspectRatio.SQUARE_1_1 else 1350

        img = Image.new("RGBA", (w, h), theme.bg_color)
        draw = ImageDraw.Draw(img)

        # 1. Subtle Background Grid Texture
        step = 90
        for x in range(0, w, step):
            draw.line([(x, 0), (x, h)], fill=(255, 255, 255, 6), width=1)
        for y in range(0, h, step):
            draw.line([(0, y), (w, y)], fill=(255, 255, 255, 6), width=1)

        # 2. Continuous Swipe Bridge (Geometric connecting element across slides)
        is_last = (slide.slide_number == total_slides)
        is_first = (slide.slide_number == 1)

        # Right-side bridging circle on slides that can be swiped forward
        if not is_last:
            bridge_y = int(h * 0.5)
            draw.ellipse([w - 40, bridge_y - 40, w + 40, bridge_y + 40], fill=theme.primary_accent)

        # Left-side matching entry curve on subsequent slides
        if not is_first:
            bridge_y = int(h * 0.5)
            draw.ellipse([-40, bridge_y - 40, 40, bridge_y + 40], fill=theme.primary_accent)

        # 3. Header Pagination Indicator: e.g. "01 / 05"
        page_str = f"{slide.slide_number:02d} / {total_slides:02d}"
        page_font = cls._get_font(26, bold=False)
        draw.text((w - 180, 70), page_str, font=page_font, fill=theme.text_secondary)

        # Author handle in top left
        if slide.author_handle:
            clean_handle = slide.author_handle if slide.author_handle.startswith("@") else f"@{slide.author_handle}"
            auth_font = cls._get_font(26, bold=True)
            draw.text((80, 70), clean_handle, font=auth_font, fill=theme.text_secondary)

        # 4. Content Layout by Archetype
        cursor_y = 150

        # Badge Pill
        badge_text = slide.tag_badge or (f"STEP {slide.slide_number:02d}" if slide.archetype == SlideArchetype.STEP_BREAKDOWN else None)
        if badge_text:
            b_font = cls._get_font(24, bold=True)
            bbox = b_font.getbbox(badge_text.upper())
            bw = (bbox[2] - bbox[0]) + 32
            bh = (bbox[3] - bbox[1]) + 18
            draw.rounded_rectangle([80, cursor_y, 80 + bw, cursor_y + bh], radius=14, fill=theme.primary_accent)
            draw.text((96, cursor_y + 8), badge_text.upper(), font=b_font, fill="#111827")
            cursor_y += bh + 40

        # Headline
        head_font = cls._get_font(52 if slide.archetype == SlideArchetype.COVER else 44, bold=True)
        words = slide.headline.split()
        lines = []
        curr = []
        for word in words:
            curr.append(word)
            test_str = " ".join(curr)
            bbox = head_font.getbbox(test_str)
            if (bbox[2] - bbox[0]) > (w - 160):
                curr.pop()
                if curr:
                    lines.append(" ".join(curr))
                curr = [word]
        if curr:
            lines.append(" ".join(curr))

        for line in lines:
            draw.text((80, cursor_y), line, font=head_font, fill=theme.text_primary)
            cursor_y += 66

        cursor_y += 20

        # Body Card (Surface container)
        card_w = w - 160
        card_h = h - cursor_y - 140
        draw.rounded_rectangle(
            [80, cursor_y, 80 + card_w, cursor_y + card_h],
            radius=24,
            fill=theme.card_bg,
            outline=(255, 255, 255, 25),
            width=2
        )

        inner_y = cursor_y + 40
        inner_x = 120

        # Body Text
        if slide.body_text:
            body_font = cls._get_font(32, bold=False)
            b_words = slide.body_text.split()
            b_lines = []
            curr_b = []
            for bw in b_words:
                curr_b.append(bw)
                test_str = " ".join(curr_b)
                bbox = body_font.getbbox(test_str)
                if (bbox[2] - bbox[0]) > (card_w - 80):
                    curr_b.pop()
                    if curr_b:
                        b_lines.append(" ".join(curr_b))
                    curr_b = [bw]
            if curr_b:
                b_lines.append(" ".join(curr_b))

            for bline in b_lines:
                draw.text((inner_x, inner_y), bline, font=body_font, fill=theme.text_secondary)
                inner_y += 46
            inner_y += 24

        # Bullet Points
        if slide.bullet_points:
            pt_font = cls._get_font(30, bold=False)
            for pt in slide.bullet_points[:5]:
                # Draw small accent bullet dot
                draw.ellipse([inner_x, inner_y + 10, inner_x + 12, inner_y + 22], fill=theme.secondary_accent)
                draw.text((inner_x + 28, inner_y), pt, font=pt_font, fill=theme.text_primary)
                inner_y += 52

        # Callout Box
        if slide.callout_box:
            callout_y = cursor_y + card_h - 110
            draw.rounded_rectangle(
                [inner_x, callout_y, inner_x + card_w - 80, callout_y + 70],
                radius=14,
                fill=(255, 223, 0, 25),
                outline=theme.primary_accent,
                width=1
            )
            c_font = cls._get_font(26, bold=True)
            draw.text((inner_x + 20, callout_y + 20), f"⚡ {slide.callout_box}", font=c_font, fill=theme.primary_accent)

        # 5. Footer Swipe Indicator Pill (on non-last slides)
        if slide.show_swipe_indicator and not is_last:
            swipe_font = cls._get_font(24, bold=True)
            sy = h - 90
            draw.text((w - 240, sy), "Swipe →", font=swipe_font, fill=theme.primary_accent)
        elif is_last:
            cta_font = cls._get_font(24, bold=True)
            sy = h - 90
            draw.text((w - 280, sy), "Save & Share ↗", font=cta_font, fill=theme.secondary_accent)

        out_file = Path(output_png_path or f"slide_{slide.slide_number:02d}.png").resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)
        img.convert("RGB").save(str(out_file), "PNG")
        return str(out_file)
