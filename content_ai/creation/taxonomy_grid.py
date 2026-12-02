"""
Taxonomy Grid & Cheat Sheet Compositor.
Inspired by @explainedbyruturaj (30 Claude Code Plugins) & @jason_swet (Visual Taxonomy).

Renders modular, categorized cheat sheet cards and Bento-box resource grids
optimized for vertical 9:16 reels, driving extreme Save Rates and algorithmic distribution.
"""
from __future__ import annotations

from typing import List, Dict, Any, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont


class TaxonomyGridCompositor:
    """
    Renders categorized cheat sheets and multi-row resource taxonomies for short-form video.
    """

    def __init__(self, width: int = 1080, height: int = 1920):
        self.width = width
        self.height = height

    def render_taxonomy_card(
        self,
        title: str,
        subtitle: str,
        categories: List[Dict[str, Any]],
        revealed_rows: Optional[int] = None,
        accent_color: str = "#FFE600"
    ) -> Image.Image:
        """
        Renders a full 1080x1920 frame featuring a structured listicle / taxonomy card.
        categories format:
        [
          {"label": "CODE", "items": ["Superpowers", "ECC", "Ponytail", "Agent Skills"], "color": "#00F0FF"},
          {"label": "RESEARCH", "items": ["Graphify", "Agent Reach", "Understand Anything"], "color": "#FFE600"},
          {"label": "TOKENS", "items": ["gstack", "Caveman", "GSD", "Claude-Mem"], "color": "#10B981"}
        ]
        """
        img = Image.new("RGBA", (self.width, self.height), (13, 13, 17, 245))  # Deep studio dark
        draw = ImageDraw.Draw(img)

        # 1. Header Banner (Safe Zone Y: 240px to 380px)
        header_y = 260
        draw.text((120, header_y), title.upper(), fill="#FFFFFF")
        draw.text((120, header_y + 40), subtitle, fill="#AAAAAA")

        # Decorative accent hairline
        draw.line([(120, header_y + 80), (900, header_y + 80)], fill=accent_color, width=3)

        # 2. Render Rows (Safe Zone Y: 400px to 1350px)
        row_y = 420
        row_height = 160
        max_rows = len(categories) if revealed_rows is None else min(revealed_rows, len(categories))

        for idx in range(max_rows):
            cat = categories[idx]
            label = cat.get("label", "CATEGORY")
            items = cat.get("items", [])
            badge_color = cat.get("color", "#00F0FF")

            # Card Container Box (Glassmorphic)
            box_x1 = 110
            box_x2 = 890
            box_y1 = row_y
            box_y2 = row_y + 130

            draw.rounded_rectangle(
                [(box_x1, box_y1), (box_x2, box_y2)],
                radius=18,
                fill=(24, 24, 32, 220),
                outline=(255, 255, 255, 30),
                width=1
            )

            # Category Badge Pill
            badge_width = max(80, len(label) * 11 + 24)
            draw.rounded_rectangle(
                [(box_x1 + 16, box_y1 + 16), (box_x1 + 16 + badge_width, box_y1 + 46)],
                radius=8,
                fill=badge_color
            )
            draw.text((box_x1 + 28, box_y1 + 23), label.upper(), fill="#111111")

            # Item Pills
            item_x = box_x1 + 20
            item_y = box_y1 + 60
            for it in items[:4]:  # up to 4 items per row
                item_w = len(it) * 8 + 18
                if item_x + item_w > box_x2 - 20:
                    break
                draw.rounded_rectangle(
                    [(item_x, item_y), (item_x + item_w, item_y + 36)],
                    radius=8,
                    fill=(40, 42, 54, 200),
                    outline=(255, 255, 255, 20),
                    width=1
                )
                draw.text((item_x + 9, item_y + 10), it, fill="#E2E8F0")
                item_x += item_w + 12

            row_y += row_height

        # 3. Bottom CTA Notice (Safe Zone Y: 1380px to 1460px)
        cta_y = 1400
        draw.rounded_rectangle(
            [(120, cta_y), (880, cta_y + 60)],
            radius=12,
            fill="#FFE600"
        )
        draw.text((220, cta_y + 20), "COMMENT 'PLUGINS' FOR THE FULL FREE LIST", fill="#111111")

        return img
