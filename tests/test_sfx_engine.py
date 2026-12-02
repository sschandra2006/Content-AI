"""
Comprehensive unit and integration tests for the Universal AI Sound Effects Engine.
Covers Modules A-J, FastAPI endpoints, Studio UI, and end-to-end video processing.
"""
from pathlib import Path
import numpy as np
from fastapi.testclient import TestClient

from content_ai.sfx_engine import (
    AudioLayer,
    AudioMixingEngine,
    AudioQualityControlEngine,
    ActionDetectionEngine,
    SFXAssetManager,
    SFXClassificationEngine,
    SFXExtractionEngine,
    SFXRecommendationEngine,
    SceneUnderstandingEngine,
    TimelineSynchronizationEngine,
    TransitionSoundEngine,
    UniversalSoundEngine,
)
from content_ai.sfx_engine._audio_io import write_wav_pcm16


def _make_tone(sr: int, dur: float, freq: float) -> np.ndarray:
    t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
    env = np.sin(np.pi * t / dur)
    mono = np.sin(2 * np.pi * freq * t) * env * 0.6
    return np.stack([mono, mono], axis=1).astype(np.float32)


def test_asset_manager_lazy_load_and_search(tmp_dir: Path):
    mgr = SFXAssetManager(root_dir=tmp_dir / "audio", max_cached_clips=2)
    wav1 = tmp_dir / "funny_impact.wav"
    wav2 = tmp_dir / "door_lock.wav"
    wav3 = tmp_dir / "bell_ding.wav"
    write_wav_pcm16(wav1, _make_tone(48000, 0.4, 300.0), sr=48000)
    write_wav_pcm16(wav2, _make_tone(48000, 0.5, 500.0), sr=48000)
    write_wav_pcm16(wav3, _make_tone(48000, 0.3, 1200.0), sr=48000)

    m1 = mgr.register_asset(wav1, category="cartoon", mood="comedic", tags=["funny", "impact"], copy_into_library=True)
    m2 = mgr.register_asset(wav2, category="locks", mood="tense", tags=["lock", "gate"], copy_into_library=True)
    m3 = mgr.register_asset(wav3, category="notifications", mood="positive", tags=["bell"], copy_into_library=True)

    # Lazy loading: nothing cached yet
    assert mgr.cache_size() == 0
    assert len(mgr.search("funny")) == 1
    assert mgr.search("gate")[0].id == m2.id

    # LRU cache bound check (max_cached_clips=2)
    _ = mgr.load_audio(m1.id)
    _ = mgr.load_audio(m2.id)
    _ = mgr.load_audio(m3.id)
    assert mgr.cache_size() == 2


def test_extractor_and_classifier(tmp_dir: Path):
    sr = 48000
    # Build 3 distinct sound bursts separated by silence
    sil = np.zeros((int(0.35 * sr), 2), dtype=np.float32)
    b1 = _make_tone(sr, 0.45, 220.0)
    b2 = _make_tone(sr, 0.55, 1400.0)
    b3 = _make_tone(sr, 0.35, 880.0)
    comp = np.concatenate([b1, sil, b2, sil, b3], axis=0)
    comp_wav = tmp_dir / "comp_test.wav"
    write_wav_pcm16(comp_wav, comp, sr=sr)

    mgr = SFXAssetManager(root_dir=tmp_dir / "audio")
    cls = SFXClassificationEngine(cache_path=tmp_dir / "cls_cache.json")
    ext = SFXExtractionEngine(asset_manager=mgr, classifier=cls)

    events = ext.extract_from_file(comp_wav)
    assert len(events) == 3
    for ev in events:
        assert Path(ev.file_path).exists()
        assert ev.metadata is not None

    # Manual boundary override test
    manual = ext.extract_from_file(comp_wav, manual_boundaries=[(0.0, 0.5), (0.8, 1.3)])
    assert len(manual) == 2


def test_transition_engine_and_recommender_and_timeline(tmp_dir: Path):
    mgr = SFXAssetManager(root_dir=tmp_dir / "audio")
    tr_eng = TransitionSoundEngine(asset_manager=mgr)
    assert tr_eng.default_path.exists()
    assert tr_eng.default_path.name == "default_whoosh.wav"

    # Seed a couple of SFX
    lock_w = tmp_dir / "lock.wav"
    pop_w = tmp_dir / "pop.wav"
    write_wav_pcm16(lock_w, _make_tone(48000, 0.4, 210.0), sr=48000)
    write_wav_pcm16(pop_w, _make_tone(48000, 0.3, 900.0), sr=48000)
    mgr.register_asset(lock_w, category="locks", mood="tense", tags=["locks", "locking", "gate"], copy_into_library=True)
    mgr.register_asset(pop_w, category="cartoon", mood="comedic", tags=["cartoon", "funny", "pop", "final_punchline"], copy_into_library=True)

    from content_ai.sfx_engine.models import DetectedAction, SceneDescription

    scenes = [
        SceneDescription(
            scene_id=1, start=0.0, end=4.0, environment="outdoor_street", mood="neutral",
            actions=[DetectedAction(action="locking", timestamp=2.5, confidence=0.95, category="object")],
        ),
        SceneDescription(
            scene_id=2, start=4.0, end=8.0, environment="bakery_interior", mood="comedic",
            actions=[DetectedAction(action="final_punchline", timestamp=6.2, confidence=0.98, category="emotional")],
        ),
    ]

    rec_eng = SFXRecommendationEngine(asset_manager=mgr, relevance_threshold=0.55)
    recs = rec_eng.recommend_for_scenes(scenes, dialogue_intervals=[(0.5, 2.0)])
    assert len(recs) >= 2

    transitions = tr_eng.plan_transitions(scenes, dialogue_intervals=[(0.5, 2.0)])
    assert len(transitions) == 1  # location changed from outdoor_street -> bakery_interior

    tl = TimelineSynchronizationEngine(total_duration=8.0, fps=30.0)
    placements = tl.build_from_recommendations(recs, transitions, asset_manager=mgr)
    assert any(p.layer == AudioLayer.TRANSITION_SFX for p in placements)
    # Never start an action SFX before its visual trigger timestamp
    for p in placements:
        if p.layer == AudioLayer.ACTION_SFX:
            assert p.start_time >= 2.45


def test_end_to_end_pipeline_on_synthetic_video(synthetic_video_path: str, tmp_dir: Path):
    eng = UniversalSoundEngine(assets_root=tmp_dir / "audio")
    eng.bootstrap_library()
    out_v = tmp_dir / "enhanced_synth.mp4"

    res = eng.process_video(
        video_path=synthetic_video_path,
        output_path=out_v,
        transcript_segments=[
            {"start": 0.1, "end": 0.7, "text": "Dave locked the door."},
            {"start": 0.8, "end": 1.4, "text": "Grandma smiled at the donut."},
        ],
    )
    assert Path(res["output_video"]).exists()
    assert Path(res["timeline_path"]).exists()
    assert Path(res["report_path"]).exists()
    qc = res["qc_report"]
    assert qc["visual_stream_preserved"] is True
    assert qc["duration_delta_ms"] <= 80.0

    # Test audio-only regeneration from edited timeline
    out_regen = tmp_dir / "regen_synth.mp4"
    regen = eng.regenerate_audio_only(synthetic_video_path, res["timeline_path"], out_regen)
    assert Path(regen["output_video"]).exists()


def test_api_and_studio_ui_routes():
    from app import app
    client = TestClient(app)

    r_ui = client.get("/sfx-studio")
    assert r_ui.status_code == 200
    assert "Universal AI Sound Effects Studio" in r_ui.text

    r_tr = client.get("/api/v1/sfx/transition")
    assert r_tr.status_code == 200
    assert "default_asset_id" in r_tr.json()

    r_list = client.get("/api/v1/sfx/assets")
    assert r_list.status_code == 200
    assert "assets" in r_list.json()
