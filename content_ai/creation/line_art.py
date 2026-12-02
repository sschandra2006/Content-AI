"""
Line Art & Hand-Drawn Doodle Callout Animator.
Inspired by Line Art Animation & Editorial Motion Graphics.

Renders progressive hand-drawn SVG-style doodle overlays (animated circles,
highlighter underlines, sketch arrows) with organic imperfect jitter for vertical video.
"""
from __future__ import annotations

import math
from typing import Tuple, List, Optional
import numpy as np
from PIL import Image, ImageDraw


class LineArtAnimator:
    """
    Renders progressive hand-drawn callout animations as RGBA overlay frames.
    """

    def __init__(self, canvas_width: int = 1080, canvas_height: int = 1920):
        self.width = canvas_width
        self.height = canvas_height

    def render_progressive_circle(
        self,
        center: Tuple[int, int],
        radius_x: int,
        radius_y: int,
        progress: float,
        color: Tuple[int, int, int, int] = (255, 230, 0, 230),
        stroke_width: int = 8
    ) -> Image.Image:
        """
        Renders a circle drawn progressively from angle 0 to 2*pi * progress.
        Adds slight jitter to simulate hand-drawn sketch lines.
        """
        img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        cx, cy = center
        total_steps = max(10, int(60 * progress))
        points: List[Tuple[int, int]] = []

        max_angle = 2.0 * math.pi * min(1.0, max(0.0, progress))
        for i in range(total_steps + 1):
            theta = (i / float(total_steps)) * max_angle - (math.pi / 2.0)
            # Subtle organic jitter (+/- 2 pixels)
            jitter_r = 1.0 + 0.02 * math.sin(i * 3.5)
            rx = radius_x * jitter_r
            ry = radius_y * jitter_r
            x = int(cx + rx * math.cos(theta))
            y = int(cy + ry * math.sin(theta))
            points.append((x, y))

        if len(points) >= 2:
            draw.line(points, fill=color, width=stroke_width, joint="curve")

        return img

    def render_progressive_underline(
        self,
        start_pt: Tuple[int, int],
        end_pt: Tuple[int, int],
        progress: float,
        color: Tuple[int, int, int, int] = (255, 220, 0, 210),
        stroke_width: int = 12
    ) -> Image.Image:
        """
        Renders a dynamic highlighter marker stroke sweeping from left to right.
        """
        img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        sx, sy = start_pt
        ex, ey = end_pt

        cur_ex = int(sx + (ex - sx) * min(1.0, max(0.0, progress)))
        cur_ey = int(sy + (ey - sy) * min(1.0, max(0.0, progress)))

        # Wave jitter for natural highlighter stroke
        steps = max(5, int(30 * progress))
        pts: List[Tuple[int, int]] = []
        for i in range(steps + 1):
            ratio = i / float(steps)
            x = int(sx + (cur_ex - sx) * ratio)
            y = int(sy + (cur_ey - sy) * ratio + 3.0 * math.sin(ratio * math.pi * 2.0))
            pts.append((x, y))

        if len(pts) >= 2:
            draw.line(pts, fill=color, width=stroke_width, joint="curve")

        return img

    def render_sketch_arrow(
        self,
        tail: Tuple[int, int],
        head: Tuple[int, int],
        progress: float,
        color: Tuple[int, int, int, int] = (255, 60, 60, 240),
        stroke_width: int = 7
    ) -> Image.Image:
        """
        Renders an animated hand-drawn arrow (shaft first, then the two barb heads).
        """
        img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        tx, ty = tail
        hx, hy = head

        # Shaft draws during progress 0.0 -> 0.75
        shaft_progress = min(1.0, progress / 0.75)
        cur_hx = int(tx + (hx - tx) * shaft_progress)
        cur_hy = int(ty + (hy - ty) * shaft_progress)

        if shaft_progress > 0.05:
            draw.line([(tx, ty), (cur_hx, cur_hy)], fill=color, width=stroke_width)

        # Arrowhead draws during progress 0.75 -> 1.0
        if progress > 0.75:
            head_prog = (progress - 0.75) / 0.25
            angle = math.atan2(hy - ty, hx - tx)
            arrow_len = 36 * head_prog

            wing1_x = int(hx - arrow_len * math.cos(angle - math.pi / 6))
            wing1_y = int(hy - arrow_len * math.sin(angle - math.pi / 6))
            wing2_x = int(hx - arrow_len * math.cos(angle + math.pi / 6))
            wing2_y = int(hy - arrow_len * math.sin(angle + math.pi / 6))

            draw.line([(hx, hy), (wing1_x, wing1_y)], fill=color, width=stroke_width)
            draw.line([(hx, hy), (wing2_x, wing2_y)], fill=color, width=stroke_width)

        return img
