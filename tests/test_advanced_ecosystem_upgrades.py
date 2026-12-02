"""
Unit and Integration Tests for Ecosystem Upgrades:
- Retake Scrubber (Ghost Editor / Herk Edit Kit)
- Spring Physics Engine (Motion-Design-Skill / Anime.js)
- Line Art Animator (Line Art Animation / Editorial Motion Graphics)
- Media Ingestion Pipeline (yt-dlp / Open Montage)
- Viral Hook Scorer & Claude SEO (Instagram Agent Skills / Claude SEO)
"""
import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from content_ai.creative.retake_scrubber import RetakeScrubber
from content_ai.motion.spring_physics import SpringMotionEngine
from content_ai.creation.line_art import LineArtAnimator
from content_ai.creation.ingestion import MediaIngestionPipeline
from content_ai.intelligence.hook_scorer import ViralHookScorer
from app import app


def test_retake_scrubber_detects_false_starts():
    scrubber = RetakeScrubber(similarity_threshold=0.60)
    segments = [
        {"text": "The secret to growing...", "start": 1.0, "end": 2.5},
        {"text": "Wait, no.", "start": 2.8, "end": 3.4},
        {"text": "The secret to growing on Instagram is consistent posting.", "start": 4.0, "end": 7.5},
        {"text": "Make sure you follow for more.", "start": 8.0, "end": 10.0}
    ]

    report = scrubber.scrub_transcript(segments)
    assert report.total_takes == 4
    assert report.discarded_takes >= 1
    assert report.retained_takes <= 3
    assert report.saved_duration_sec > 0.0

    # Ensure final attempt is preserved
    retained_texts = [t.text for t in report.takes if t.is_retained]
    assert "The secret to growing on Instagram is consistent posting." in retained_texts

    edl = scrubber.generate_edl(segments)
    assert len(edl) >= 1
    assert all("in_point" in clip for clip in edl)


def test_spring_physics_overshoot_and_trajectory():
    engine = SpringMotionEngine()

    # Analytical spring evaluation
    pos_start = engine.spring(0.0, duration=0.5, start_val=1.0, end_val=1.2)
    pos_end = engine.spring(0.5, duration=0.5, start_val=1.0, end_val=1.2)
    assert pytest.approx(pos_start, abs=0.01) == 1.0
    assert pytest.approx(pos_end, abs=0.05) == 1.2

    # Trajectory generation
    traj = engine.generate_punch_in_trajectory(fps=30, duration_sec=0.4, start_scale=1.0, target_scale=1.25)
    assert len(traj) == 12  # 30 * 0.4
    assert traj[0] == 1.0
    assert max(traj) >= 1.20  # Reaches target or overshoots slightly


def test_line_art_animator_renders_rgba_overlays():
    animator = LineArtAnimator(canvas_width=540, canvas_height=960)

    # Circle
    circle_img = animator.render_progressive_circle(center=(270, 480), radius_x=100, radius_y=80, progress=0.8)
    assert circle_img.size == (540, 960)
    assert circle_img.mode == "RGBA"

    # Underline
    underline_img = animator.render_progressive_underline(start_pt=(100, 500), end_pt=(400, 500), progress=0.5)
    assert underline_img.size == (540, 960)

    # Arrow
    arrow_img = animator.render_sketch_arrow(tail=(150, 700), head=(350, 500), progress=0.9)
    assert arrow_img.size == (540, 960)


def test_media_ingestion_sanitization_and_status(tmp_path):
    pipeline = MediaIngestionPipeline(storage_dir=tmp_path)
    clean_name = pipeline._sanitize_filename("test/video:special*chars?")
    assert "/" not in clean_name
    assert ":" not in clean_name

    # Check handling of invalid / unreachable URL
    res = pipeline.download_audio("invalid_protocol://local_fake_url_12345.xyz/audio.mp3")
    assert res["status"] == "ERROR"


def test_viral_hook_scorer_and_seo():
    scorer = ViralHookScorer()

    # Contrarian hook
    report_contrarian = scorer.score_hook("Stop doing this if you want to grow on Instagram")
    assert report_contrarian["archetype"] == "contrarian"
    assert report_contrarian["retention_score"] >= 8.0
    assert report_contrarian["passed_gauntlet"] is True

    # Quantifiable proof
    report_proof = scorer.score_hook("How I made $5,000 in 3 days using this AI tool")
    assert report_proof["archetype"] == "quantifiable_proof"
    assert report_proof["retention_score"] >= 8.0

    # Low score warning
    report_weak = scorer.score_hook("Hello everyone")
    assert report_weak["retention_score"] < 7.0
    assert len(report_weak["recommendations"]) > 0

    # SEO metadata generator
    seo = scorer.generate_seo_metadata("Stop Using ChatGPT Like This", topic="ai_prompts", platform="tiktok")
    assert seo["platform"] == "tiktok"
    assert "#techtok" in seo["hashtags"]
    assert "Stop Using ChatGPT Like This" in seo["description"]


def test_fastapi_ecosystem_endpoints():
    client = TestClient(app)

    # Hook Score Endpoint
    res_hook = client.post("/api/v1/intelligence/hook-score", json={"hook_text": "Don't ignore this viral reel hack"})
    assert res_hook.status_code == 200
    hook_data = res_hook.json()
    assert "retention_score" in hook_data
    assert "estimated_dropoff_3s" in hook_data

    # SEO Endpoint
    res_seo = client.post("/api/v1/intelligence/seo", json={
        "title_hook": "5 Free AI Tools",
        "topic": "productivity",
        "platform": "youtube"
    })
    assert res_seo.status_code == 200
    seo_data = res_seo.json()
    assert "#Shorts" in seo_data["hashtags"]

    # Scrub Retakes Endpoint
    res_scrub = client.post("/api/v1/creative/scrub-retakes", json={
        "segments": [
            {"text": "Today I will show you...", "start": 0.5, "end": 2.0},
            {"text": "Today I will show you how to automate your content.", "start": 2.5, "end": 5.5}
        ]
    })
    assert res_scrub.status_code == 200
    scrub_data = res_scrub.json()
    assert scrub_data["total_takes"] == 2
    assert "edl" in scrub_data
