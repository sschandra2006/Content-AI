"""
Mobile Safe-Zone Pre-Flight Linter & Auto-Fixer.
Enforces the 1080x1920 Universal Mobile Safe Zone across Instagram, TikTok, and YouTube Shorts.

Guarantees captions, face framing, callout badges, and diagrams remain 100% visible
and free from occlusion by native platform UI (Right-rail like/comment/share, bottom caption/ticker, top status bar).
"""
from __future__ import annotations

from typing import Dict, List, Any, Tuple
from dataclasses import dataclass


@dataclass
class SafeZoneLintResult:
    passed: bool
    violations: List[str]
    original_box: Tuple[int, int, int, int]
    corrected_box: Tuple[int, int, int, int]
    occlusion_risk_score: float  # 0.0 (safe) to 1.0 (heavily occluded)


class SafeZoneLinter:
    """
    Validates and auto-corrects bounding coordinates against the 1080x1920 Short-Form Safe Zone.
    """

    # Master Safe-Zone Boundaries (1080x1920)
    SAFE_TOP = 220
    SAFE_BOTTOM_IG = 1540
    SAFE_BOTTOM_YT = 1440  # YouTube Shorts has taller subscribe pill & title
    SAFE_LEFT = 100
    SAFE_RIGHT_IG = 900
    SAFE_RIGHT_YT = 880

    def lint_box(self, x1: int, y1: int, x2: int, y2: int, platform: str = "instagram") -> SafeZoneLintResult:
        """
        Tests a bounding box (x1, y1, x2, y2) against native short-form UI danger zones.
        Supports platform-specific geometry for Instagram Reels vs. YouTube Shorts.
        """
        violations: List[str] = []
        is_youtube = platform.lower() in ("youtube", "shorts", "yt")
        safe_bottom = self.SAFE_BOTTOM_YT if is_youtube else self.SAFE_BOTTOM_IG
        safe_right = self.SAFE_RIGHT_YT if is_youtube else self.SAFE_RIGHT_IG

        # 1. Top Danger Zone (0 - 220px)
        if y1 < self.SAFE_TOP:
            violations.append(f"TOP_STATUSBAR_OCCLUSION: y1 ({y1}px) is in the top 0-220px system header zone.")

        # 2. Bottom Danger Zone (1440px for YT, 1540px for IG)
        if y2 > safe_bottom:
            violations.append(f"BOTTOM_UI_OCCLUSION: y2 ({y2}px) exceeds safe bottom limit {safe_bottom}px on {platform.upper()}.")

        # 3. Right Rail Danger Zone (880px for YT, 900px for IG)
        if x2 > safe_right:
            violations.append(f"RIGHT_RAIL_OCCLUSION: x2 ({x2}px) is in right-rail {safe_right}-1080px (like, comment, share, save buttons).")

        # 4. Left Margin Buffer (0 - 100px)
        if x1 < self.SAFE_LEFT:
            violations.append(f"LEFT_BEZEL_OCCLUSION: x1 ({x1}px) violates left buffer 100px.")

        passed = len(violations) == 0

        # Auto-correct box
        corr_x1, corr_y1, corr_x2, corr_y2 = self.auto_fit(x1, y1, x2, y2, platform=platform)

        # Occlusion risk score
        risk = min(1.0, len(violations) * 0.35)

        return SafeZoneLintResult(
            passed=passed,
            violations=violations,
            original_box=(x1, y1, x2, y2),
            corrected_box=(corr_x1, corr_y1, corr_x2, corr_y2),
            occlusion_risk_score=round(risk, 2)
        )

    def auto_fit(self, x1: int, y1: int, x2: int, y2: int, platform: str = "instagram") -> Tuple[int, int, int, int]:
        """
        Clamps and shifts bounding box coordinates so it sits completely within the Universal Safe Zone.
        Preserves original box width and height where possible.
        """
        is_youtube = platform.lower() in ("youtube", "shorts", "yt")
        safe_bottom = self.SAFE_BOTTOM_YT if is_youtube else self.SAFE_BOTTOM_IG
        safe_right = self.SAFE_RIGHT_YT if is_youtube else self.SAFE_RIGHT_IG

        w = x2 - x1
        h = y2 - y1

        max_allowed_w = safe_right - self.SAFE_LEFT
        max_allowed_h = safe_bottom - self.SAFE_TOP

        final_w = min(w, max_allowed_w)
        final_h = min(h, max_allowed_h)

        new_x1 = max(self.SAFE_LEFT, min(x1, safe_right - final_w))
        new_y1 = max(self.SAFE_TOP, min(y1, safe_bottom - final_h))
        new_x2 = new_x1 + final_w
        new_y2 = new_y1 + final_h

        return int(new_x1), int(new_y1), int(new_x2), int(new_y2)
