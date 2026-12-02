"""
Tests for OneTake Jump-Cutter & Punch-In Engine.
"""
from pathlib import Path
from content_ai.creative.onetake_cutter import OneTakeCutter


def test_onetake_cutter_initialization():
    cutter = OneTakeCutter()
    assert cutter.whisper_model_name == "base"


def test_onetake_speech_detection(synthetic_video_path: str):
    cutter = OneTakeCutter()
    ranges = cutter.detect_speech_ranges(synthetic_video_path, silence_thresh_sec=0.28)
    assert len(ranges) >= 1
    start, end = ranges[0]
    assert start >= 0.0
    assert end > start


def test_onetake_process_talking_head(synthetic_video_path: str, tmp_dir: Path):
    out_video = tmp_dir / "onetake_cut.mp4"
    cutter = OneTakeCutter()
    res = cutter.process_talking_head(
        input_video=synthetic_video_path,
        output_video=str(out_video),
        silence_thresh_sec=0.28
    )
    assert Path(res).exists()
    assert Path(res).stat().st_size > 500
