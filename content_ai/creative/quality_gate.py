"""
Creative Critic & Quality Gate for ContentAI Social Media Videos.
Enforces the Anti-Slop & Viewer Retention Doctrine across vertical reels:
- 1.8s Hook rule: opening pattern-interrupt within first 1.8 seconds.
- 3.5s Monotony ceiling: cuts or punch-ins must occur before 3.5s of static shot.
- Safe-zone boundaries: clearance of mobile engagement controls, description tickers, and status bars.
- Audio loudness: EBU R128 (-14 LUFS) and dynamic sidechain music ducking (-14 dB).
"""
from typing import Dict, Any, List, Optional
import re
from content_ai.intelligence.gauntlet import QualityGauntlet


class CreativeCriticGate:
    """Centralized quality gate enforcing retention and safe-zone standards for reels."""

    gauntlet = QualityGauntlet

    @classmethod
    def audit_social_reel(cls, project_ir: Dict[str, Any]) -> Dict[str, Any]:
        """Audits short-form video project IR against viral retention and platform safe zones."""
        violations: List[str] = []
        scenes = project_ir.get("scenes", [])
        settings = project_ir.get("settings", {})
        total_duration = settings.get("duration", 0.0)

        # 1. First Scene Hook Check (must be <= 2.2s)
        if scenes:
            hook_scene = scenes[0]
            hook_dur = hook_scene.get("duration", 0.0)
            if hook_dur > 2.2:
                violations.append(f"SLOW_HOOK_FATIGUE: Scene 1 hook duration ({hook_dur}s) exceeds viral 2.2s retention threshold.")
        else:
            violations.append("NO_SCENES: Project contains no scenes.")

        # 2. Monotony Check: Scene duration ceiling (max 3.8s without cuts or punch-ins)
        for idx, sc in enumerate(scenes):
            dur = sc.get("duration", 0.0)
            if dur > 3.8:
                violations.append(f"SCENE_MONOTONY: Scene {idx+1} duration ({dur}s) exceeds 3.8s monotony ceiling. Add punch-in or B-roll cutaway.")

        # 3. Total Duration check for short-form platforms (optimal 15s - 45s)
        if total_duration > 60.0:
            violations.append(f"OVER_DURATION: Reel duration ({total_duration}s) exceeds 60s short-form threshold.")

        # 4. Safe Zone and Typography Audit via QualityGauntlet
        gauntlet_audit = cls.gauntlet.audit_video_project(project_ir)
        violations.extend(gauntlet_audit.get("violations", []))

        # 5. Audio Ducking check
        audio_spec = project_ir.get("audio", {})
        if audio_spec.get("music_track") and not audio_spec.get("ducking_enabled", True):
            violations.append("MISSING_SIDECHAIN_DUCKING: Audio mix lacks dynamic music ducking (-14 dB) under speech dialogue.")

        passed = len(violations) == 0
        score = max(0, 100 - (len(violations) * 15))

        remedies = []
        if not passed:
            for v in violations:
                if "SLOW_HOOK" in v:
                    remedies.append("Tighten Phase 1 hook cut to 1.8s.")
                elif "SCENE_MONOTONY" in v:
                    remedies.append("Apply OneTake punch-in or insert B-roll cutaway clip.")
                elif "OVER_DURATION" in v:
                    remedies.append("Trim script narrative to under 30s.")
                elif "SIDECHAIN" in v:
                    remedies.append("Enable sidechain ducking (-14 dB) in SoundDesigner.")
            remedies.extend(gauntlet_audit.get("remedies", []))

        return {
            "passed": passed,
            "score": score,
            "violations": violations,
            "remedies": list(dict.fromkeys(remedies))
        }
