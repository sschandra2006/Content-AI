"""
Tests for Creative Critic Gate.
"""
from content_ai.creative.quality_gate import CreativeCriticGate


def test_creative_critic_clean_reel_passes():
    project = {
        "aspect_ratio": "9:16",
        "title_y": 260,
        "caption_y": 1440,
        "text_max_x": 880,
        "settings": {"duration": 18.0},
        "scenes": [
            {"name": "Hook", "duration": 1.8},
            {"name": "Body", "duration": 3.0},
            {"name": "CTA", "duration": 2.5}
        ],
        "audio": {"ducking_enabled": True}
    }

    audit = CreativeCriticGate.audit_social_reel(project)
    assert audit["passed"] is True
    assert audit["score"] == 100
    assert len(audit["violations"]) == 0


def test_creative_critic_flags_slow_hook_and_monotony():
    project = {
        "aspect_ratio": "9:16",
        "settings": {"duration": 25.0},
        "scenes": [
            {"name": "Slow Hook", "duration": 3.5},
            {"name": "Boring Long Monotone Shot", "duration": 6.0}
        ]
    }

    audit = CreativeCriticGate.audit_social_reel(project)
    assert audit["passed"] is False
    assert any("SLOW_HOOK_FATIGUE" in v for v in audit["violations"])
    assert any("SCENE_MONOTONY" in v for v in audit["violations"])
