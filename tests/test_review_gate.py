"""
Tests for ContentAI Human-in-the-Loop Review Gate.
Guarantees publishing invariants: zero unapproved reels are ever posted.
"""
import pytest
from pathlib import Path
from content_ai.review.gate import ReviewGate
from content_ai.review.models import ReelStatus


def test_load_manifest_summary(sample_manifest_path: str):
    gate = ReviewGate(sample_manifest_path)
    summary = gate.get_summary()

    assert len(summary) == 2
    assert summary[0]["id"] == "reel_01"
    assert summary[0]["title"] == "SAFE ZONE SECRET"
    assert summary[0]["status"] == "PENDING_REVIEW"
    assert summary[1]["id"] == "reel_02"


def test_approve_individual_reel(sample_manifest_path: str):
    gate = ReviewGate(sample_manifest_path)
    approved = gate.approve(["reel_01"])

    assert approved == ["reel_01"]

    # Verify persistence
    gate_reloaded = ReviewGate(sample_manifest_path)
    approved_reels = gate_reloaded.get_approved_reels()
    assert len(approved_reels) == 1
    assert approved_reels[0].id == "reel_01"
    assert approved_reels[0].status == ReelStatus.APPROVED


def test_approve_all_reels(sample_manifest_path: str):
    gate = ReviewGate(sample_manifest_path)
    approved = gate.approve(None)  # None = approve all

    assert len(approved) == 2
    assert set(approved) == {"reel_01", "reel_02"}

    gate_reloaded = ReviewGate(sample_manifest_path)
    approved_reels = gate_reloaded.get_approved_reels()
    assert len(approved_reels) == 2


def test_reject_reel_with_reason(sample_manifest_path: str):
    gate = ReviewGate(sample_manifest_path)
    rejected = gate.reject(["reel_02"], reason="Audio out of sync")

    assert rejected == ["reel_02"]

    gate_reloaded = ReviewGate(sample_manifest_path)
    assert gate_reloaded.manifest.reels[1].status == ReelStatus.REJECTED
    assert gate_reloaded.manifest.reels[1].rejection_reason == "Audio out of sync"
    assert len(gate_reloaded.get_approved_reels()) == 0


def test_missing_manifest_raises():
    with pytest.raises(FileNotFoundError):
        ReviewGate("non_existent_manifest.json")
