"""
Tests for Social Media Image Generation Engine in ContentAI.
Validates optical prompt director, procedural synthesis, typography compositing, and engine exports.
"""
import io
import pytest
from pathlib import Path
from PIL import Image

from content_ai.images.models import (
    SocialPostFormat, POST_DIMENSION_MAP, SocialImageRequest, SocialImageResponse
)
from content_ai.images.optical_director import OpticalPromptDirector
from content_ai.images.compositor import SocialImageCompositor
from content_ai.images.providers.public_ai import PublicAIDiffusionAdapter
from content_ai.images.engine import SocialImageEngine


def test_optical_prompt_director():
    raw = "minimalist desk setup with glowing keyboard"
    expanded = OpticalPromptDirector.expand_prompt(
        raw_prompt=raw,
        style="photorealistic",
        reserve_negative_space=True
    )
    assert raw in expanded
    assert "85mm f/1.4" in expanded or "lighting" in expanded.lower()
    assert "negative space" in expanded.lower() or "upper composition" in expanded.lower()

    neg = OpticalPromptDirector.build_negative_prompt()
    assert "plastic skin" in neg
    assert "watermark" in neg


def test_public_ai_procedural_fallback():
    adapter = PublicAIDiffusionAdapter()
    req = SocialImageRequest(prompt="Dark sleek workspace")
    raw_bytes, mime, cost = adapter._generate_procedural_fallback(req, 1080, 1350)

    assert mime == "image/png"
    assert cost == 0.0
    assert len(raw_bytes) > 1000

    img = Image.open(io.BytesIO(raw_bytes))
    assert img.size == (1080, 1350)
    assert img.mode in ("RGB", "RGBA")


def test_social_image_compositor(tmp_dir):
    canvas = Image.new("RGBA", (1080, 1350), (15, 23, 42, 255))
    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    out_file = tmp_dir / "test_composite.png"

    result_path = SocialImageCompositor.composite_social_post(
        base_image_bytes=buf.getvalue(),
        format_type=SocialPostFormat.FEED_PORTRAIT_4_5,
        headline_text="THE 10X SECRET",
        subheading_text="Stop doing manual busywork today",
        badge_text="EXCLUSIVE GUIDE",
        author_handle="@leadcreator",
        author_name="Alex Vance",
        output_png_path=str(out_file)
    )

    assert Path(result_path).exists()
    assert Path(result_path).stat().st_size > 1000

    loaded = Image.open(result_path)
    assert loaded.size == (1080, 1350)


def test_social_image_engine_formats(tmp_dir):
    engine = SocialImageEngine()

    # 1:1 Square
    req_1_1 = SocialImageRequest(
        prompt="Cyberpunk laboratory with glowing neural cores",
        format_type=SocialPostFormat.FEED_SQUARE_1_1,
        headline_text="CYBERCORE V2",
        badge_text="UPDATE",
        author_handle="@neuralpulse"
    )
    out_1_1 = tmp_dir / "post_1_1.png"
    res_1_1 = engine.generate_post_image(req_1_1, output_png_path=str(out_1_1))

    assert Path(res_1_1.image_path).exists()
    assert res_1_1.width == 1080
    assert res_1_1.height == 1080
    assert res_1_1.format_type == SocialPostFormat.FEED_SQUARE_1_1
    assert res_1_1.cost_usd == 0.0

    # 4:5 Portrait
    req_4_5 = SocialImageRequest(
        prompt="Luxury obsidian watch face with golden indices",
        format_type=SocialPostFormat.FEED_PORTRAIT_4_5,
        headline_text="CHRONO OBSIDIAN",
        badge_text="LIMITED EDITION"
    )
    out_4_5 = tmp_dir / "post_4_5.png"
    res_4_5 = engine.generate_post_image(req_4_5, output_png_path=str(out_4_5))

    assert Path(res_4_5.image_path).exists()
    assert res_4_5.width == 1080
    assert res_4_5.height == 1350


def test_social_image_engine_validation():
    engine = SocialImageEngine()
    req_empty = SocialImageRequest(prompt="")
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        engine.generate_post_image(req_empty)
