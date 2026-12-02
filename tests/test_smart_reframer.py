"""
Tests for Smart Reframer (9:16 Subject-Centering & Safe-Zone Clamping).
"""
from pathlib import Path
from content_ai.motion.smart_reframer import SmartReframer


def test_smart_reframer_initialization():
    reframer = SmartReframer()
    assert reframer.smoothing_factor == 0.12


def test_smart_reframer_execution(synthetic_video_path: str, tmp_dir: Path):
    out_video = tmp_dir / "reframed_9_16.mp4"
    reframer = SmartReframer()
    res = reframer.reframe_to_vertical(
        input_video=synthetic_video_path,
        output_video=str(out_video),
        focal_override_x=0.5
    )
    assert Path(res).exists()
    assert Path(res).stat().st_size > 500
