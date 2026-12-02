"""
Tests for Master Social Motion Engine & Directing Pipeline.
"""
from pathlib import Path
from content_ai.motion.engine import SocialMotionEngine
from content_ai.motion.footage_auditor import FootageAuditor
from content_ai.motion.ad_director import AdDirectorAgent
from content_ai.motion.ad_critic import AdCriticAgent
from content_ai.motion.templates import MotionTemplateRegistry
from content_ai.motion.broll_cutaway import BRollCutawayEngine


def test_footage_auditor(synthetic_video_path: str):
    auditor = FootageAuditor()
    report = auditor.audit_footage(synthetic_video_path)
    assert report.total_duration > 0.0
    assert len(report.shots) >= 1
    assert len(report.top_hook_candidates) >= 1


def test_ad_director_5_phase_funnel():
    director = AdDirectorAgent()
    ir = director.build_creative_ad_plan(brief="Stop scrolling this is the safe zone secret")
    assert ir["schemaVersion"] == "1.1.0"
    assert len(ir["scenes"]) == 5
    assert ir["scenes"][0]["id"] == "scene_1_hook"
    assert ir["scenes"][0]["duration"] <= 2.0


def test_ad_critic_audit_and_auto_correction():
    critic = AdCriticAgent()
    flawed_ir = {
        "scenes": [
            {"id": "sc_1", "duration": 3.5},
            {"id": "sc_2", "duration": 5.0}
        ],
        "settings": {"duration": 8.5}
    }
    audit = critic.audit_ad_timeline(flawed_ir)
    assert audit["passed"] is False

    healed = critic.auto_correct_timeline(flawed_ir, audit)
    healed_audit = critic.audit_ad_timeline(healed)
    assert healed["scenes"][0]["duration"] <= 2.0
    assert healed["scenes"][1]["duration"] <= 3.8


def test_motion_templates():
    templates = MotionTemplateRegistry.list_templates()
    assert len(templates) >= 6
    assert any(t["id"] == "flash_sale" for t in templates)
    assert any(t["id"] == "saas_launch" for t in templates)
    assert any(t["id"] == "kinetic_velocity" for t in templates)

    hydrated = MotionTemplateRegistry.hydrate_template("kinetic_velocity", duration=15.0)
    assert len(hydrated["scenes"]) == 5
    assert hydrated["settings"]["aspectRatio"] == "9:16"


def test_broll_cutaway_engine():
    words = [
        {"word": "Our", "start": 0.0, "end": 0.3},
        {"word": "revenue", "start": 0.4, "end": 0.9},
        {"word": "grew", "start": 1.0, "end": 1.4}
    ]
    clips = ["clip_chart.mp4"]
    cutaways = BRollCutawayEngine.match_cutaways_to_transcript(words, clips)
    assert len(cutaways) == 1
    assert cutaways[0]["theme"] == "finance"
    assert cutaways[0]["trigger_word"] == "revenue"


def test_social_motion_engine_end_to_end_generate(synthetic_video_path: str, tmp_dir: Path):
    out_video = tmp_dir / "social_reel_directed.mp4"
    engine = SocialMotionEngine()
    res = engine.generate_social_reel(
        brief="Stop wasting hours on manual editing. Here is the secret.",
        output_mp4_path=str(out_video),
        source_footage=synthetic_video_path,
        duration=3.0,
        film_style="aura_obsidian"
    )
    assert res["status"] == "SUCCESS"
    assert Path(res["video_path"]).exists()
    assert Path(res["video_path"]).stat().st_size > 500
