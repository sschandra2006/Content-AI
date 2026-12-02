"""
Unit Tests for Anime Framed Letterbox Card Template Compositor.
"""
import pytest
from pathlib import Path
from PIL import Image
import numpy as np
import cv2

from content_ai.creation.anime_framed_template import AnimeFramedTemplateCompositor


def test_anime_overlay_rendering(tmp_path):
    out_png = tmp_path / "test_anime_overlay.png"
    card_rect = (40, 460, 1040, 1460)

    res = AnimeFramedTemplateCompositor.render_overlay_frame(
        hook_lines=[
            [("Bro", "red"), ("has", "white"), ("no", "yellow"), ("interest", "white")],
            [("in", "lavender"), ("the", "cyan"), ("goddess", "pink"), ("💀", "white")]
        ],
        card_rect=card_rect,
        output_png_path=str(out_png),
        dialogue_subtitle="MEDEKAAA"
    )

    assert Path(res).exists()
    with Image.open(res) as img:
        assert img.size == (1080, 1920)
        assert img.mode == "RGBA"


def test_anime_rounded_mask_rendering(tmp_path):
    out_mask = tmp_path / "test_mask.png"
    res = AnimeFramedTemplateCompositor.render_rounded_mask(
        width=1000,
        height=1000,
        corner_radius=32,
        output_png_path=str(out_mask)
    )

    assert Path(res).exists()
    with Image.open(res) as img:
        assert img.size == (1000, 1000)
        assert img.mode == "L"


def test_anime_compositing_synthetic_clip(tmp_path):
    # Create a tiny 1-second 30fps synthetic video clip (640x360)
    clip_path = tmp_path / "synthetic_anime.mp4"
    out_reel = tmp_path / "composite_anime_reel.mp4"

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(str(clip_path), fourcc, 30.0, (640, 360))
    for i in range(30):
        frame = np.zeros((360, 640, 3), dtype=np.uint8)
        frame[:] = (120 + i * 2, 40, 80)  # anime-like gradient
        writer.write(frame)
    writer.release()

    res = AnimeFramedTemplateCompositor.composite_anime_reel(
        source_clip_path=str(clip_path),
        output_mp4_path=str(out_reel),
        card_width=600,
        card_height=600,
        dialogue_subtitle="SUGOI"
    )

    assert res["status"] == "SUCCESS"
    assert Path(res["output_path"]).exists()
