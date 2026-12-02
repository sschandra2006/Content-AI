"""
Tests for Thumbnail & Reel Cover Generator in ContentAI.
Validates video frame extraction, profile grid center-safe typography, and multi-format composites.
"""
import pytest
from pathlib import Path
from PIL import Image

from content_ai.thumbnails.models import ThumbnailFormat, ThumbnailSpec
from content_ai.thumbnails.generator import ThumbnailGenerator


def test_extract_frame_from_video(synthetic_video_path, tmp_dir):
    out_frame = tmp_dir / "extracted_frame.png"
    extracted = ThumbnailGenerator.extract_frame_from_video(
        video_path=synthetic_video_path,
        timestamp_sec=0.5,
        output_png_path=str(out_frame)
    )

    assert Path(extracted).exists()
    img = Image.open(extracted)
    assert img.width == 1080
    assert img.height == 1920


def test_generate_thumbnail_from_video(synthetic_video_path, tmp_dir):
    out_thumb = tmp_dir / "reel_cover.png"
    spec = ThumbnailSpec(
        video_path=synthetic_video_path,
        timestamp_sec=0.5,
        title_hook="SECRET RETENTION HACK",
        subtitle_text="Never lose another viewer",
        badge_text="PRO STRATEGY",
        format_type=ThumbnailFormat.REEL_COVER_9_16,
        output_png_path=str(out_thumb)
    )

    thumb_path = ThumbnailGenerator.generate_thumbnail(spec)
    assert Path(thumb_path).exists()

    img = Image.open(thumb_path)
    assert img.size == (1080, 1920)
    assert img.mode in ("RGB", "RGBA")


def test_generate_thumbnail_youtube_16_9(tmp_dir):
    # Static background fallback
    bg_img = Image.new("RGBA", (1920, 1080), (10, 15, 30, 255))
    bg_path = tmp_dir / "synth_bg.png"
    bg_img.save(str(bg_path), "PNG")

    out_thumb = tmp_dir / "yt_thumb.png"
    spec = ThumbnailSpec(
        background_image_path=str(bg_path),
        title_hook="HOW TO BUILD 10X APPS",
        subtitle_text="Zero to Production in 24 Hours",
        badge_text="FULL COURSE",
        format_type=ThumbnailFormat.YOUTUBE_THUMB_16_9,
        output_png_path=str(out_thumb)
    )

    thumb_path = ThumbnailGenerator.generate_thumbnail(spec)
    assert Path(thumb_path).exists()

    img = Image.open(thumb_path)
    assert img.size == (1920, 1080)


def test_generate_thumbnail_procedural_fallback(tmp_dir):
    out_thumb = tmp_dir / "fallback_cover.png"
    spec = ThumbnailSpec(
        title_hook="NO MEDIA REQUIRED",
        badge_text="DARK LUXURY",
        format_type=ThumbnailFormat.FEED_POST_4_5,
        output_png_path=str(out_thumb)
    )

    thumb_path = ThumbnailGenerator.generate_thumbnail(spec)
    assert Path(thumb_path).exists()

    img = Image.open(thumb_path)
    assert img.size == (1080, 1350)
