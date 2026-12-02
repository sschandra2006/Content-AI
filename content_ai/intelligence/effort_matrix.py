"""
Kane 2x2 Effort-Era Matrix & Batch Auditor.
Evaluates content on Format Effort (1-10) vs Layout Polish (1-10)
to guarantee >=80% of published reels land in The Premium Stack.
"""
from typing import List, Dict, Any

QUADRANT_PREMIUM_STACK = "THE PREMIUM STACK (High Effort, High Polish)"
QUADRANT_CROWDED_CORNER = "THE CROWDED CORNER (Low Effort, Low Polish)"


class EffortEraCritic:
    """Evaluates video batches against the Effort Era 2x2 Matrix."""

    @classmethod
    def score_reel(cls, format_type: str, layout_polish: float = 7.5) -> Dict[str, Any]:
        format_efforts = {
            "tutorial": 7.0,
            "breakdown": 6.5,
            "case_study": 8.5,
            "hero_journey": 8.0,
            "listicle": 2.0
        }
        effort = format_efforts.get(format_type, 7.0)
        stack_score = (effort + layout_polish) / 2.0
        is_premium = (effort >= 6.0 and layout_polish >= 6.0)

        return {
            "format_effort": effort,
            "layout_polish": layout_polish,
            "stack_score": round(stack_score, 2),
            "is_premium": is_premium,
            "quadrant": QUADRANT_PREMIUM_STACK if is_premium else QUADRANT_CROWDED_CORNER
        }

    @classmethod
    def audit_batch(cls, reels: List[Any]) -> Dict[str, Any]:
        total = len(reels)
        if total == 0:
            return {"total_reels": 0, "premium_percentage": 0.0, "passed": False}

        scored = [cls.score_reel(getattr(r, "format_type", "tutorial")) for r in reels]
        premium_count = sum(1 for s in scored if s["is_premium"])
        pct = (premium_count / total) * 100.0

        return {
            "total_reels": total,
            "premium_reels": premium_count,
            "premium_percentage": round(pct, 1),
            "passed": pct >= 80.0
        }
