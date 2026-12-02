"""
Human-in-the-Loop Review Gate for ContentAI.
Guarantees strict publishing invariants: zero unapproved reels are ever posted.
Provides structured review, approve, reject, and batch serialization.
"""
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
import logging

from content_ai.review.models import BatchManifest, StagedReelIR, ReelStatus

logger = logging.getLogger(__name__)


class ReviewGate:
    """Manages staged reel approval ledger."""

    def __init__(self, manifest_path: str):
        self.manifest_file = Path(manifest_path).resolve()
        if not self.manifest_file.exists():
            raise FileNotFoundError(f"Manifest not found: {self.manifest_file}")
        self.manifest = self._load()

    def _load(self) -> BatchManifest:
        data = json.loads(self.manifest_file.read_text(encoding="utf-8"))
        return BatchManifest.model_validate(data)

    def _save(self) -> None:
        self.manifest_file.write_text(self.manifest.model_dump_json(indent=2), encoding="utf-8")

    def get_summary(self) -> List[Dict[str, Any]]:
        """Returns structured review summary for all staged reels."""
        return [
            {
                "id": r.id,
                "title": r.title,
                "format": r.format_type,
                "duration": f"{r.duration_seconds}s",
                "status": r.status.value,
                "video": str(Path(r.video_path).name),
                "caption_preview": (r.caption[:60] + "...") if len(r.caption) > 60 else r.caption
            }
            for r in self.manifest.reels
        ]

    def approve(self, reel_ids: Optional[List[str]] = None) -> List[str]:
        """Approves specified reels (or all if reel_ids is None)."""
        approved = []
        target_ids = set(reel_ids) if reel_ids else None

        for r in self.manifest.reels:
            if target_ids is None or r.id in target_ids:
                r.status = ReelStatus.APPROVED
                approved.append(r.id)

        self._save()
        logger.info(f"Approved {len(approved)} reels in batch {self.manifest.batch_id}.")
        return approved

    def reject(self, reel_ids: List[str], reason: str = "Creator rejected") -> List[str]:
        """Rejects specified reels with a rejection reason."""
        rejected = []
        target_ids = set(reel_ids)

        for r in self.manifest.reels:
            if r.id in target_ids:
                r.status = ReelStatus.REJECTED
                r.rejection_reason = reason
                rejected.append(r.id)

        self._save()
        logger.info(f"Rejected {len(rejected)} reels.")
        return rejected

    def get_approved_reels(self) -> List[StagedReelIR]:
        """Returns only reels marked as APPROVED."""
        return [r for r in self.manifest.reels if r.status == ReelStatus.APPROVED]
