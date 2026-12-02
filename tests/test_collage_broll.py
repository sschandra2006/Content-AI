"""
Tests for Collage B-Roll Multi-Panel Mosaic Generator.
"""
import pytest
from pathlib import Path
from content_ai.creative.collage_broll import CollageBRollGenerator


def test_collage_no_clips_raises():
    with pytest.raises(ValueError):
        CollageBRollGenerator.render_bento_mosaic([], "out.mp4")


def test_collage_2_panel_bento(synthetic_video_path: str, tmp_dir: Path):
    out_p = tmp_dir / "mosaic_2.mp4"
    res = CollageBRollGenerator.render_bento_mosaic(
        clips=[synthetic_video_path, synthetic_video_path],
        output_path=str(out_p),
        duration=1.5
    )
    assert Path(res).exists()
    assert Path(res).stat().st_size > 500


def test_collage_3_panel_bento(synthetic_video_path: str, tmp_dir: Path):
    out_p = tmp_dir / "mosaic_3.mp4"
    res = CollageBRollGenerator.render_bento_mosaic(
        clips=[synthetic_video_path, synthetic_video_path, synthetic_video_path],
        output_path=str(out_p),
        duration=1.5
    )
    assert Path(res).exists()
    assert Path(res).stat().st_size > 500


def test_collage_4_panel_bento(synthetic_video_path: str, tmp_dir: Path):
    out_p = tmp_dir / "mosaic_4.mp4"
    res = CollageBRollGenerator.render_bento_mosaic(
        clips=[synthetic_video_path, synthetic_video_path, synthetic_video_path, synthetic_video_path],
        output_path=str(out_p),
        duration=1.5
    )
    assert Path(res).exists()
    assert Path(res).stat().st_size > 500
