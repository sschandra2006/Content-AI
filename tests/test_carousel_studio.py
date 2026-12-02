"""
Tests for Multi-Slide Carousel Studio in ContentAI.
Validates outline generator, slide renderer, swipe bridge geometry, and LinkedIn PDF compilation.
"""
import pytest
from pathlib import Path
from PIL import Image

from content_ai.carousel.models import (
    CarouselAspectRatio, SlideArchetype, CarouselTheme, CarouselSlideSpec, CarouselProjectIR
)
from content_ai.carousel.renderer import CarouselSlideRenderer
from content_ai.carousel.builder import CarouselBuilder


def test_carousel_outline_creation():
    project = CarouselBuilder.create_project_outline(
        topic="SaaS Growth Engine",
        num_slides=5,
        aspect_ratio=CarouselAspectRatio.PORTRAIT_4_5,
        author_handle="@growthhacker",
        author_name="Growth Hacker"
    )

    assert project.topic == "SaaS Growth Engine"
    assert len(project.slides) == 5
    assert project.slides[0].archetype == SlideArchetype.COVER
    assert project.slides[1].archetype == SlideArchetype.PROBLEM
    assert project.slides[2].archetype == SlideArchetype.STEP_BREAKDOWN
    assert project.slides[3].archetype == SlideArchetype.STEP_BREAKDOWN
    assert project.slides[4].archetype == SlideArchetype.OUTRO_CTA
    assert project.author_handle == "@growthhacker"


def test_carousel_slide_renderer(tmp_dir):
    theme = CarouselTheme()
    slide = CarouselSlideSpec(
        slide_number=2,
        archetype=SlideArchetype.STEP_BREAKDOWN,
        tag_badge="STEP 01",
        headline="Isolate Your Bottleneck",
        body_text="Most founders focus on top-of-funnel traffic when onboarding conversion is broken.",
        bullet_points=[
            "Map full conversion drop-off",
            "Eliminate 3 unnecessary sign-up fields",
            "Instrument instant activation metrics"
        ],
        callout_box="Expected impact: +35% retained users",
        author_handle="@growthhacker"
    )

    out_file = tmp_dir / "slide_02.png"
    rendered = CarouselSlideRenderer.render_slide(
        slide=slide,
        theme=theme,
        aspect_ratio=CarouselAspectRatio.PORTRAIT_4_5,
        total_slides=5,
        output_png_path=str(out_file)
    )

    assert Path(rendered).exists()
    img = Image.open(rendered)
    assert img.size == (1080, 1350)


def test_carousel_builder_end_to_end(tmp_dir):
    project = CarouselBuilder.create_project_outline(
        topic="AI Prompt Engineering",
        num_slides=4,
        aspect_ratio=CarouselAspectRatio.PORTRAIT_4_5,
        author_handle="@promptmaster"
    )

    deck = CarouselBuilder.render_carousel_deck(
        project=project,
        output_dir=str(tmp_dir / "deck_out"),
        generate_pdf=True
    )

    assert deck["total_slides"] == 4
    assert len(deck["slide_images"]) == 4
    for s_path in deck["slide_images"]:
        assert Path(s_path).exists()
        assert Path(s_path).stat().st_size > 1000

    # Verify LinkedIn PDF exists and is non-empty
    pdf_path = deck["pdf_document"]
    assert pdf_path is not None
    assert Path(pdf_path).exists()
    assert Path(pdf_path).suffix.lower() == ".pdf"
    assert Path(pdf_path).stat().st_size > 5000


def test_carousel_square_ratio(tmp_dir):
    project = CarouselBuilder.create_project_outline(
        topic="Minimalist Code",
        num_slides=3,
        aspect_ratio=CarouselAspectRatio.SQUARE_1_1,
        author_handle="@cleancoder"
    )

    deck = CarouselBuilder.render_carousel_deck(
        project=project,
        output_dir=str(tmp_dir / "square_deck"),
        generate_pdf=False
    )

    assert deck["aspect_ratio"] == "1:1"
    assert len(deck["slide_images"]) == 3
    img = Image.open(deck["slide_images"][0])
    assert img.size == (1080, 1080)
    assert deck["pdf_document"] is None
