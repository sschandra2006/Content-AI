"""
Tests for NLE Timeline Exporter (EDL & FCPXML).
"""
from pathlib import Path
from content_ai.creative.timeline_export import NLETimelineExporter, seconds_to_smpte


def test_seconds_to_smpte():
    assert seconds_to_smpte(0.0, fps=30) == "00:00:00:00"
    assert seconds_to_smpte(1.5, fps=30) == "00:00:01:15"
    assert seconds_to_smpte(65.0, fps=30) == "00:01:05:00"


def test_export_cmx3600_edl(tmp_dir: Path):
    project_ir = {
        "title": "Test_Reel",
        "settings": {"fps": 30},
        "scenes": [
            {"id": "sc_1", "name": "Hook", "duration": 1.8},
            {"id": "sc_2", "name": "Body", "duration": 3.2}
        ]
    }
    edl_file = tmp_dir / "timeline.edl"
    res = NLETimelineExporter.export_cmx3600_edl(project_ir, str(edl_file))

    assert Path(res).exists()
    content = edl_file.read_text(encoding="utf-8")
    assert "TITLE: Test_Reel" in content
    assert "001  AX" in content
    assert "002  AX" in content
    assert "FROM CLIP NAME: Hook" in content


def test_export_fcpxml(tmp_dir: Path):
    project_ir = {
        "title": "Test_Reel",
        "settings": {"fps": 30},
        "scenes": [
            {"id": "sc_1", "name": "Hook", "duration": 1.8},
            {"id": "sc_2", "name": "Body", "duration": 3.2}
        ]
    }
    xml_file = tmp_dir / "timeline.fcpxml"
    res = NLETimelineExporter.export_fcpxml(project_ir, str(xml_file))

    assert Path(res).exists()
    content = xml_file.read_text(encoding="utf-8")
    assert "<fcpxml version=\"1.9\">" in content
    assert "FFVideoFormat1080x1920p30" in content
    assert "<spine>" in content
