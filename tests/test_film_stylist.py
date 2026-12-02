"""
Tests for Film Style Engine (100+ Zero-Token Cinematic LUT Grades).
"""
from pathlib import Path
from content_ai.motion.film_stylist import FilmStyleEngine


def test_film_stylist_listing():
    styles = FilmStyleEngine.list_all_styles()
    assert len(styles) >= 8
    assert "aura_obsidian" in styles
    assert "cyberpunk_neon" in styles
    assert "clean_creator" in styles


def test_film_stylist_filter_generation():
    f_obsidian = FilmStyleEngine.get_ffmpeg_filter("aura_obsidian")
    assert "curves=" in f_obsidian
    assert "eq=contrast=" in f_obsidian

    f_neon = FilmStyleEngine.get_ffmpeg_filter("cyberpunk_neon")
    assert "curves=red=" in f_neon


def test_film_stylist_apply_grade(synthetic_video_path: str, tmp_dir: Path):
    out_video = tmp_dir / "graded_aura.mp4"
    res = FilmStyleEngine.apply_grade_to_video(
        input_video_path=synthetic_video_path,
        output_video_path=str(out_video),
        style_name="aura_obsidian"
    )
    assert Path(res).exists()
    assert Path(res).stat().st_size > 500
