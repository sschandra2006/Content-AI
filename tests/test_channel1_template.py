"""Unit tests for Channel 1 Dave & Grandma story template validation and helpers."""
from pathlib import Path
import numpy as np
import pytest
from PIL import ImageFont

pytest.importorskip("channels.channel_1_roblox.scripts.generate_from_template")
from channels.channel_1_roblox.scripts.generate_from_template import (
    StoryBeat,
    StoryPlace,
    apply_camera_motion,
    load_story_template,
    render_from_template,
    render_placeholder_scene,
    validate_sfx_references,
)


TEMPLATE_PATH = Path("channels/channel_1_roblox/templates/dave_grandma_story_template.json")


def test_dave_grandma_template_schema_and_acts():
    tpl = load_story_template(TEMPLATE_PATH)
    assert tpl.fps == 60
    assert tpl.resolution == (1080, 1920)
    assert tpl.cast.dave["name"] == "Dave"
    assert tpl.cast.grandma["name"] == "Grandma"
    assert len(tpl.beats) == 19
    acts = {b.act for b in tpl.beats}
    assert acts == {1, 2, 3, 4, 5, 6, 7}
    assert any("dave" in b.characters for b in tpl.beats)
    assert any("grandma" in b.characters for b in tpl.beats)


def test_template_sfx_assets_and_dry_run():
    tpl = load_story_template(TEMPLATE_PATH)
    assert validate_sfx_references(tpl) == []
    assert render_from_template(TEMPLATE_PATH, dry_run=True) is None


def test_subtitle_rejects_more_than_two_lines():
    with pytest.raises(ValueError):
        StoryBeat(
            id="bad",
            act=1,
            place_id="world_orbit",
            characters=["dave"],
            text="Line one two three.",
            subtitle="LINE 1\nLINE 2\nLINE 3",
        )


def test_camera_motion_and_placeholder_frame_dimensions():
    frame = np.zeros((1920, 1080, 3), dtype=np.uint8)
    zoomed = apply_camera_motion(frame, "push_in", 0.5)
    assert zoomed.shape == (1920, 1080, 3)

    place = StoryPlace(id="park", label="Sunny Park", visual_prompt="Roblox park")
    beat = StoryBeat(
        id="b1", act=1, place_id="park", characters=["dave"], text="Hi.", subtitle="HI."
    )
    placeholder = render_placeholder_scene(place, beat, ImageFont.load_default())
    assert placeholder.shape == (1920, 1080, 3)
