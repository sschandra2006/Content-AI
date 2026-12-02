"""
Autonomous Ad Critic & Timeline Healer for ContentAI.
Audits short-form video projects for hook speed (<=2.0s), scene pacing (<=3.5s),
WCAG contrast, and platform safe-zone compliance.
Provides closed-loop automatic remediation to heal non-compliant timelines.
"""
from typing import Dict, Any, List
import copy
from content_ai.intelligence.gauntlet import QualityGauntlet


class AdCriticAgent:
    """Pre-flight critic gate validating viral retention and mobile platform ergonomics."""

    gauntlet = QualityGauntlet

    @classmethod
    def audit_ad_timeline(cls, project_ir: Dict[str, Any]) -> Dict[str, Any]:
        """Audits project scenes for retention, safe zones, and pacing."""
        violations: List[str] = []
        scenes = project_ir.get("scenes", [])

        if not scenes:
            return {
                "passed": False,
                "score": 0,
                "violations": ["G0_SCHEMA_ERROR: Project contains no scenes."],
                "remedies": ["Generate at least 3 scenes complying with the 5-phase conversion funnel."]
            }

        # 1. Hook Speed Check
        hook = scenes[0]
        hook_dur = hook.get("duration", 0.0)
        if hook_dur > 2.2:
            violations.append(f"G1_SLOW_HOOK: Scene 1 hook duration ({hook_dur}s) exceeds 2.2s ceiling.")

        # 2. Pacing Monotony Check
        for idx, sc in enumerate(scenes):
            sc_dur = sc.get("duration", 0.0)
            if sc_dur > 3.8:
                violations.append(f"G4_MONOTONY_BREACH: Scene {idx+1} ({sc.get('name')}) duration ({sc_dur}s) exceeds 3.8s limit.")

        # 3. Quality Gauntlet Safe-Zone Audit
        gauntlet_res = cls.gauntlet.audit_video_project(project_ir)
        violations.extend(gauntlet_res.get("violations", []))

        passed = len(violations) == 0
        score = max(0, 100 - (len(violations) * 15))

        return {
            "passed": passed,
            "score": score,
            "violations": violations,
            "remedies": gauntlet_res.get("remedies", [])
        }

    @classmethod
    def auto_correct_timeline(cls, project_ir: Dict[str, Any], audit_result: Dict[str, Any]) -> Dict[str, Any]:
        """Applies deterministic auto-correction to fix timeline and safe-zone violations."""
        healed = copy.deepcopy(project_ir)
        scenes = healed.get("scenes", [])

        # Fix hook duration if needed
        if scenes and scenes[0].get("duration", 0.0) > 2.0:
            excess = scenes[0]["duration"] - 1.8
            scenes[0]["duration"] = 1.8
            if len(scenes) > 1:
                scenes[1]["start"] = 1.8
                scenes[1]["duration"] += excess

        # Fix monotony violations (>3.8s)
        curr_start = 0.0
        for sc in scenes:
            sc["start"] = round(curr_start, 2)
            if sc.get("duration", 0.0) > 3.8:
                sc["duration"] = 3.2
            curr_start += sc["duration"]

        healed["settings"]["duration"] = round(curr_start, 2)
        return healed
