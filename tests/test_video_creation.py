"""
Tests for ContentAI Video Creation Studio.
Validates Vector Pill rendering, Kinetic Caption compilation (.ass),
Procedural overlays, Shotcraft cinematography, and Template routing.
"""
from pathlib import Path
from PIL import Image

from content_ai.creation.pills import VectorPillRenderer
from content_ai.creation.models import PillStyleSpec, KineticWordToken, VisualFormatType
from content_ai.creation.captions import KineticCaptionEngine
from content_ai.creation.overlays import ProceduralOverlayCompositor
from content_ai.creation.shotcraft import ShotcraftCatalog
from content_ai.creation.router import TemplateRouter
from content_ai.creation.video_factory import UniversalVideoFactory


def test_vector_pill_renderer(tmp_dir: Path):
    out_png = tmp_dir / "pill_test.png"
    rendered_path = VectorPillRenderer.render_pill_image(
        text="SAFE ZONE SECRET",
        style=PillStyleSpec(bg_color_hex="#FFDF00", text_color_hex="#111827", corner_radius=40),
        output_png_path=str(out_png)
    )

    assert Path(rendered_path).exists()
    img = Image.open(rendered_path)
    assert img.mode == "RGBA"
    assert img.width >= 560
    assert img.height >= 80


def test_kinetic_caption_burst_chunking():
    tokens = [
        KineticWordToken(word="This", start=0.0, end=0.3),
        KineticWordToken(word="is", start=0.31, end=0.5),
        KineticWordToken(word="a", start=0.51, end=0.7),
        KineticWordToken(word="test", start=0.71, end=1.0),
        KineticWordToken(word="burst", start=1.01, end=1.4),
        KineticWordToken(word="sequence", start=1.41, end=1.8),
    ]

    bursts = KineticCaptionEngine.chunk_into_bursts(tokens, max_words_per_burst=3)
    assert len(bursts) == 2
    assert len(bursts[0]) == 3
    assert len(bursts[1]) == 3


def test_kinetic_caption_ass_generation(tmp_dir: Path):
    tokens = KineticCaptionEngine.create_synthetic_tokens_from_text(
        script_text="Never place text outside safe zones in short form reels",
        total_duration=10.0,
        start_offset=0.5,
        highlight_keywords=["safe", "zones", "reels"]
    )
    assert len(tokens) == 10

    ass_path = tmp_dir / "captions.ass"
    res = KineticCaptionEngine.generate_ass(tokens, str(ass_path))

    assert Path(res).exists()
    content = ass_path.read_text(encoding="utf-8")
    assert "[Script Info]" in content
    assert "PlayResX: 1080" in content
    assert "PlayResY: 1920" in content
    assert "CaptionActivePill" in content
    assert "Dialogue:" in content
    assert "\\rCaptionActivePill" in content


def test_procedural_overlays(tmp_dir: Path):
    green_p = tmp_dir / "green.png"
    ProceduralOverlayCompositor.render_green_safezone_plate(str(green_p))
    assert green_p.exists()
    g_img = Image.open(green_p)
    assert g_img.size == (1080, 1920)
    assert g_img.mode == "RGBA"

    red_p = tmp_dir / "red.png"
    ProceduralOverlayCompositor.render_red_danger_plate(str(red_p))
    assert red_p.exists()
    r_img = Image.open(red_p)
    assert r_img.size == (1080, 1920)

    dash_p = tmp_dir / "dash.png"
    ProceduralOverlayCompositor.render_dashed_guidelines_plate(str(dash_p))
    assert dash_p.exists()


def test_shotcraft_recipes():
    recipes = ShotcraftCatalog.RECIPES
    assert "hero_punch_in" in recipes
    assert "human_safezone_sweep" in recipes
    assert "code_diff_wipe" in recipes
    assert "metric_odometer_pop" in recipes

    hero = recipes["hero_punch_in"]
    assert hero["duration"] > 0
    assert "zoompan" in hero["ffmpeg_filter"]


def test_template_router_inference():
    # Route code velocity
    r_code = TemplateRouter.route_format(brief_or_text="How to run git commit and npm build in docker")
    assert r_code["format_type"] == VisualFormatType.CODE_VELOCITY

    # Route metric explainer
    r_metric = TemplateRouter.route_format(brief_or_text="We reached 500k ARR with 42% retention")
    assert r_metric["format_type"] == VisualFormatType.METRIC_EXPLAINER

    # Route tweet aura
    r_tweet = TemplateRouter.route_format(brief_or_text="the aura of this man is unmatched")
    assert r_tweet["format_type"] == VisualFormatType.TWEET_AURA

    # Explicit override
    r_override = TemplateRouter.route_format(
        brief_or_text="random text",
        explicit_format="human_educational"
    )
    assert r_override["format_type"] == VisualFormatType.HUMAN_EDUCATIONAL


def test_universal_video_factory_initialization():
    factory = UniversalVideoFactory()
    assert factory.human_compositor is not None
    assert factory.tweet_compositor is not None
    assert isinstance(factory.use_nvenc, bool)


def test_end_to_end_safezone_reel_render(synthetic_video_path: str, tmp_dir: Path):
    out_reel = tmp_dir / "rendered_reel.mp4"
    factory = UniversalVideoFactory()
    final_path = factory.render_reel(
        format_type=VisualFormatType.HUMAN_EDUCATIONAL,
        source_video_path=synthetic_video_path,
        output_mp4_path=str(out_reel),
        title_hook="SAFE ZONE SECRET",
        duration=1.5
    )

    assert Path(final_path).exists()
    assert Path(final_path).stat().st_size > 1000
