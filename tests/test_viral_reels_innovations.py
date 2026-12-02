"""
Unit and Integration Tests for Viral Instagram Reels Innovations:
- DM Keyword Funnel Generator (@explainedbyruturaj, @jason_swet)
- Taxonomy Grid & Listicle Compositor (@explainedbyruturaj)
- Mobile Safe-Zone Linter & Auto-Fixer (1080x1920 Universal Safe Zone)
- Seamless Loop Synthesizer (@kallawaymarketing, @forseth.ai)
"""
import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from content_ai.intelligence.dm_funnel import DMFunnelGenerator
from content_ai.creation.taxonomy_grid import TaxonomyGridCompositor
from content_ai.intelligence.safezone_linter import SafeZoneLinter
from content_ai.creative.loop_synthesizer import SeamlessLoopSynthesizer
from app import app


def test_dm_funnel_generation():
    gen = DMFunnelGenerator()

    # Topic match
    pkg = gen.generate(topic="claude code plugins")
    assert pkg.keyword == "PLUGINS"
    assert "Comment 'PLUGINS'" in pkg.spoken_cta
    assert pkg.pill_overlay_box["y1"] >= 1300  # Stays above bottom danger zone
    assert "manychat_trigger" in dir(pkg)
    assert "PLUGINS" in pkg.manychat_trigger["trigger_keywords"]

    # Custom keyword
    custom_pkg = gen.generate(topic="custom", custom_keyword="BLUEPRINT", custom_asset="System Map")
    assert custom_pkg.keyword == "BLUEPRINT"
    assert "System Map" in custom_pkg.spoken_cta


def test_taxonomy_grid_compositor():
    comp = TaxonomyGridCompositor(width=540, height=960)
    categories = [
        {"label": "CODE", "items": ["Superpowers", "ECC", "Ponytail"], "color": "#00F0FF"},
        {"label": "TOKENS", "items": ["GSD", "Caveman", "Graphify"], "color": "#FFE600"}
    ]

    img = comp.render_taxonomy_card(
        title="30 BEST CLAUDE PLUGINS",
        subtitle="Sorted by capability",
        categories=categories
    )

    assert img.size == (540, 960)
    assert img.mode == "RGBA"


def test_safezone_linter_and_autofit():
    linter = SafeZoneLinter()

    # Box violating right-rail (x2 = 1050 > 900) and bottom UI (y2 = 1600 > 1540)
    res_violation = linter.lint_box(x1=200, y1=1400, x2=1050, y2=1650)
    assert res_violation.passed is False
    assert any("RIGHT_RAIL" in v for v in res_violation.violations)
    assert any("BOTTOM_UI" in v for v in res_violation.violations)
    assert res_violation.occlusion_risk_score > 0.0

    # Auto-corrected box must be completely safe
    corr_x1, corr_y1, corr_x2, corr_y2 = res_violation.corrected_box
    res_corrected = linter.lint_box(corr_x1, corr_y1, corr_x2, corr_y2)
    assert res_corrected.passed is True
    assert corr_x2 <= 900
    assert corr_y2 <= 1540

    # Perfectly safe box
    res_safe = linter.lint_box(x1=150, y1=300, x2=850, y2=500)
    assert res_safe.passed is True
    assert len(res_safe.violations) == 0

    # YouTube Shorts specific bottom test (y2 = 1480 is safe on IG <= 1540, but violates YT <= 1440)
    res_yt_violation = linter.lint_box(x1=200, y1=1000, x2=800, y2=1480, platform="youtube")
    assert res_yt_violation.passed is False
    assert any("BOTTOM_UI" in v for v in res_yt_violation.violations)
    assert res_yt_violation.corrected_box[3] <= 1440


def test_seamless_loop_synthesizer():
    synth = SeamlessLoopSynthesizer()

    # Abrupt ending
    rep_abrupt = synth.audit_loop(
        opening_sentence="The number one secret to viral reels.",
        closing_sentence="Thanks for watching this video."
    )
    assert rep_abrupt.is_seamless is False
    assert rep_abrupt.loop_score < 7.0
    assert rep_abrupt.recommended_bridge is not None

    # Grammatical infinite loop
    rep_infinity = synth.audit_loop(
        opening_sentence="The number one secret to viral reels.",
        closing_sentence="And that is the exact reason why"
    )
    assert rep_infinity.is_seamless is True
    assert rep_infinity.loop_score >= 8.5
    assert rep_infinity.transition_type == "grammatical_infinity_loop"


def test_fastapi_viral_reels_endpoints():
    client = TestClient(app)

    # DM Funnel Endpoint
    res_funnel = client.post("/api/v1/intelligence/dm-funnel", json={"topic": "marketing content"})
    assert res_funnel.status_code == 200
    funnel_data = res_funnel.json()
    assert funnel_data["keyword"] == "STACK"
    assert "spoken_cta" in funnel_data

    # SafeZone Lint Endpoint
    res_lint = client.post("/api/v1/intelligence/safezone-lint", json={"x1": 50, "y1": 100, "x2": 950, "y2": 1600})
    assert res_lint.status_code == 200
    lint_data = res_lint.json()
    assert lint_data["passed"] is False
    assert len(lint_data["violations"]) >= 2
    assert "corrected_box" in lint_data

    # Loop Audit Endpoint
    res_loop = client.post("/api/v1/creative/audit-loop", json={
        "opening_sentence": "How to scale your personal brand.",
        "closing_sentence": "Which brings us right back to"
    })
    assert res_loop.status_code == 200
    loop_data = res_loop.json()
    assert loop_data["is_seamless"] is True
