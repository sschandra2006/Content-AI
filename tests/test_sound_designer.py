"""
Tests for Sound Designer & Tri-Tier Foley Audio Engine.
"""
from pathlib import Path
from content_ai.motion.sound_designer import SoundDesigner


def test_sound_designer_extract_cues():
    designer = SoundDesigner()
    project = {
        "scenes": [
            {
                "start": 0.0,
                "foley_cues": [{"sound": "whoosh_slide", "timestamp_sec": 0.0}]
            },
            {
                "start": 1.8,
                "foley_cues": [{"sound": "sub_impact_heavy", "timestamp_sec": 0.2}]
            }
        ]
    }
    cues = designer.extract_sfx_cues_from_project(project)
    assert len(cues) == 2
    assert cues[0]["sound"] == "whoosh_slide"
    assert cues[0]["timestamp_sec"] == 0.0
    assert cues[1]["sound"] == "sub_impact_heavy"
    assert cues[1]["timestamp_sec"] == 2.0


def test_sound_designer_mastering(synthetic_video_path: str, tmp_dir: Path):
    designer = SoundDesigner()
    out_video = tmp_dir / "mastered_audio.mp4"
    res = designer.master_audio_track(
        video_path=synthetic_video_path,
        voiceover_path=None,
        music_path=None,
        sfx_cues=[],
        output_path=str(out_video)
    )
    assert Path(res).exists()
    assert Path(res).stat().st_size > 500
