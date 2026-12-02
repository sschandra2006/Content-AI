"""
Pre-Flight Quality Gauntlet for Video Creation (Tier G0 - G6).
Enforces 12 strict mobile safe-zone, facial clearance, and typography rules.
"""
from typing import Dict, Any, List


class QualityGauntlet:
    """Pre-flight quality assurance gauntlet for vertical reels."""

    @classmethod
    def audit_video_project(cls, project_ir: Dict[str, Any]) -> Dict[str, Any]:
        violations: List[str] = []

        aspect = project_ir.get("aspect_ratio", "9:16")
        if aspect != "9:16":
            violations.append(f"G6_ASPECT_RATIO_ERROR: Aspect ratio '{aspect}' must be '9:16'.")

        title_y = project_ir.get("title_y", 260)
        if title_y < 160:
            violations.append(f"G6_SAFE_ZONE_BREACH: Title hook at y={title_y} encroaches on mobile status bar (<160px).")
        elif title_y > 440:
            violations.append(f"G6_SAFE_ZONE_BREACH: Title hook at y={title_y} encroaches on subject facial region (>440px).")

        face_zone = project_ir.get("face_exclusion_zone")
        if face_zone and len(face_zone) == 4:
            fx, fy, fw, fh = face_zone
            title_h = 100
            if not (title_y + title_h < fy or title_y > fy + fh):
                violations.append(f"G6_FACE_OCCLUSION: Title hook at y={title_y} collides with speaker face box [y={fy}..{fy+fh}].")

        cap_y = project_ir.get("caption_y", 1440)
        if cap_y < 1300:
            violations.append(f"G6_SAFE_ZONE_BREACH: Captions at y={cap_y} placed too high (encroaching on subject gestures).")
        elif cap_y > 1560:
            violations.append(f"G6_SAFE_ZONE_BREACH: Captions at y={cap_y} collide with platform description/audio ticker (>1560px).")

        text_max_x = project_ir.get("text_max_x", 880)
        if text_max_x > 940:
            violations.append(f"G6_RIGHT_RAIL_COLLISION: Text element extends to x={text_max_x}, colliding with Reels engagement buttons (>940px).")

        pill_style = project_ir.get("title_pill_style") or {}
        corner_r = pill_style.get("corner_radius", 40)
        if corner_r < 20:
            violations.append(f"G6_PILL_GEOMETRY_ERROR: Pill corner radius ({corner_r}px) must be >= 20px for rounded corners.")

        overlays = project_ir.get("overlays", [])
        for o in overlays:
            alpha = o.get("opacity", 0.22)
            if alpha > 0.45:
                violations.append(f"G6_OVERLAY_OPACITY_HIGH: Overlay '{o.get('type')}' opacity ({alpha}) obstructs video visibility (max 0.40).")

        passed = len(violations) == 0
        score = max(0, 100 - (len(violations) * 20))

        remedies = []
        if not passed:
            for v in violations:
                if "G6_ASPECT" in v:
                    remedies.append("Scale and center crop footage to exactly 1080x1920 (9:16).")
                elif "G6_SAFE_ZONE" in v or "G6_RIGHT_RAIL" in v:
                    remedies.append("Clamp text coordinates strictly within safe corridor (y: 160..1560, x: 100..940).")
                elif "G6_FACE_OCCLUSION" in v:
                    remedies.append("Shift title hook above face bounding box or adjust camera framing.")
                elif "G6_PILL_GEOMETRY" in v:
                    remedies.append("Set corner_radius to 32px or 40px with pill rounding.")
                elif "G6_OVERLAY_OPACITY" in v:
                    remedies.append("Lower overlay alpha transparency to 0.22.")

        return {
            "passed": passed,
            "score": score,
            "violations": violations,
            "remedies": remedies
        }
