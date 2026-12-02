"""
Unit and Integration Tests for Meme Generator & Reaction Cutaway Engine.
"""
import pytest
from pathlib import Path
from PIL import Image
from fastapi.testclient import TestClient

from content_ai.creation.meme_generator import (
    MemeArchetypeCatalog,
    MemePlateGenerator,
    VideoMemeInjector
)
from app import app


def test_meme_archetype_catalog_listing():
    archetypes = MemeArchetypeCatalog.list_archetypes()
    assert len(archetypes) >= 6
    ids = [a["id"] for a in archetypes]
    assert "wait_what" in ids
    assert "emotional_damage" in ids
    assert "gigachad_sigma" in ids
    assert "gta_wasted" in ids


def test_meme_archetype_trigger_matching():
    # Shock match
    res_shock = MemeArchetypeCatalog.match_transcript_text("Wait, what just happened in this server?")
    assert res_shock["archetype_id"] == "wait_what"
    assert "what" in res_shock["matched_triggers"] or "wait" in res_shock["matched_triggers"]

    # Blunder match
    res_blunder = MemeArchetypeCatalog.match_transcript_text("White blundered their Queen and took massive damage")
    assert res_blunder["archetype_id"] == "emotional_damage"

    # Flex / Genius match
    res_flex = MemeArchetypeCatalog.match_transcript_text("The grandmaster played a brilliant calculated king sacrifice")
    assert res_flex["archetype_id"] == "gigachad_sigma"

    # Elimination match
    res_wasted = MemeArchetypeCatalog.match_transcript_text("He was eliminated and fell into the void")
    assert res_wasted["archetype_id"] == "gta_wasted"


def test_meme_card_rendering_dimensions_and_safezone(tmp_path):
    out_png = tmp_path / "test_meme_card.png"
    result_path = MemePlateGenerator.create_meme_card(
        caption_text="WHEN YOU HAVE -100 SPEED",
        output_path=str(out_png),
        archetype_id="skull_bruh",
        card_theme="dark"
    )

    assert Path(result_path).exists()
    with Image.open(result_path) as img:
        assert img.size == (1080, 1920)
        assert img.mode == "RGBA"


def test_meme_sticker_rendering(tmp_path):
    out_png = tmp_path / "test_reaction_sticker.png"
    result_path = MemePlateGenerator.create_reaction_sticker(
        text="EMOTIONAL DAMAGE",
        output_path=str(out_png),
        archetype_id="emotional_damage"
    )

    assert Path(result_path).exists()
    with Image.open(result_path) as img:
        assert img.size == (500, 240)
        assert img.mode == "RGBA"


def test_auto_plan_memes_from_transcript():
    words = [
        {"word": "In", "start": 0.0},
        {"word": "this", "start": 0.3},
        {"word": "world", "start": 0.6},
        {"word": "speed", "start": 1.0},
        {"word": "wait", "start": 4.5},
        {"word": "what", "start": 4.8},
        {"word": "happened", "start": 5.2},
        {"word": "then", "start": 9.0},
        {"word": "he", "start": 13.0},
        {"word": "blundered", "start": 14.0},
        {"word": "everything", "start": 14.5}
    ]

    planned = VideoMemeInjector.auto_plan_memes_from_transcript(words, max_memes=2, min_spacing_sec=5.0)
    assert len(planned) >= 1
    assert any(p["archetype"] in ["wait_what", "emotional_damage", "skull_bruh"] for p in planned)


def test_fastapi_meme_endpoints(tmp_path):
    client = TestClient(app)

    # 1. Listing
    resp_list = client.get("/api/v1/meme/archetypes")
    assert resp_list.status_code == 200
    assert len(resp_list.json()) >= 6

    # 2. Suggestion
    resp_sug = client.post("/api/v1/meme/suggest", json={"text": "He played a brilliant sacrifice like a gigachad"})
    assert resp_sug.status_code == 200
    data = resp_sug.json()
    assert data["archetype_id"] == "gigachad_sigma"

    # 3. Card Creation
    resp_card = client.post("/api/v1/meme/card", json={
        "caption": "BRUTAL QUEEN SACRIFICE",
        "archetype_id": "gigachad_sigma",
        "output_filename": "api_test_meme.png"
    })
    assert resp_card.status_code == 200
    assert Path(resp_card.json()["output_path"]).exists()

    # 4. Plan from transcript
    resp_plan = client.post("/api/v1/meme/plan", json={
        "word_segments": [
            {"word": "Wait", "start": 2.0},
            {"word": "what", "start": 2.2},
            {"word": "is", "start": 2.5},
            {"word": "this", "start": 2.8}
        ]
    })
    assert resp_plan.status_code == 200
    assert resp_plan.json()["count"] >= 1
