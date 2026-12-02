"""
Tests for ContentAI Pre-Flight Quality Gauntlet.
Audits mobile safe zones, facial occlusion, typography, and overlay transparency.
"""
from content_ai.intelligence.gauntlet import QualityGauntlet


def test_clean_project_passes_gauntlet():
    clean_project = {
        "aspect_ratio": "9:16",
        "title_y": 260,
        "caption_y": 1440,
        "text_max_x": 880,
        "face_exclusion_zone": [300, 500, 480, 550],  # y: 500..1050 (title at 260 is clear)
        "title_pill_style": {"corner_radius": 40},
        "overlays": [{"type": "green_safezone", "opacity": 0.22}]
    }

    audit = QualityGauntlet.audit_video_project(clean_project)
    assert audit["passed"] is True
    assert audit["score"] == 100
    assert len(audit["violations"]) == 0
    assert len(audit["remedies"]) == 0


def test_aspect_ratio_violation():
    project = {"aspect_ratio": "16:9"}
    audit = QualityGauntlet.audit_video_project(project)
    assert audit["passed"] is False
    assert any("G6_ASPECT_RATIO_ERROR" in v for v in audit["violations"])


def test_title_hook_safe_zone_breaches():
    # Encroaching on status bar (<160px)
    audit_high = QualityGauntlet.audit_video_project({"title_y": 120})
    assert audit_high["passed"] is False
    assert any("status bar (<160px)" in v for v in audit_high["violations"])

    # Encroaching on subject face (>440px)
    audit_low = QualityGauntlet.audit_video_project({"title_y": 500})
    assert audit_low["passed"] is False
    assert any("subject facial region (>440px)" in v for v in audit_low["violations"])


def test_face_occlusion_detection():
    # Title placed at y=260 with title_h=100 (range 260..360), face box at fy=300 (collision!)
    project = {
        "title_y": 260,
        "face_exclusion_zone": [300, 300, 480, 600]
    }
    audit = QualityGauntlet.audit_video_project(project)
    assert audit["passed"] is False
    assert any("G6_FACE_OCCLUSION" in v for v in audit["violations"])


def test_caption_safe_zone_breaches():
    # Too high
    audit_high = QualityGauntlet.audit_video_project({"caption_y": 1200})
    assert any("encroaching on subject gestures" in v for v in audit_high["violations"])

    # Too low (colliding with description / music ticker)
    audit_low = QualityGauntlet.audit_video_project({"caption_y": 1600})
    assert any("platform description/audio ticker" in v for v in audit_low["violations"])


def test_right_rail_collision():
    audit = QualityGauntlet.audit_video_project({"text_max_x": 980})
    assert any("G6_RIGHT_RAIL_COLLISION" in v for v in audit["violations"])


def test_overlay_opacity_violation():
    project = {
        "overlays": [{"type": "red_danger", "opacity": 0.65}]
    }
    audit = QualityGauntlet.audit_video_project(project)
    assert any("G6_OVERLAY_OPACITY_HIGH" in v for v in audit["violations"])
