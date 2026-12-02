"""
Social-First Direct-Response Ad Director for ContentAI.
Compiles creative briefs and video audit telemetry into high-converting
5-phase conversion funnels strictly optimized for vertical reels (<30s).
"""
from typing import Dict, Any, Optional
from content_ai.motion.models import FootageAuditReport


class AdDirectorAgent:
    """Direct-Response Ad Director for ContentAI short-form video creation."""

    def __init__(self, target_duration: float = 18.0, target_aspect: str = "9:16"):
        self.target_duration = min(target_duration, 29.5)
        self.target_aspect = target_aspect

    def build_creative_ad_plan(
        self,
        brief: str,
        audit: Optional[FootageAuditReport] = None,
        target_duration: Optional[float] = None,
        target_aspect: Optional[str] = None
    ) -> Dict[str, Any]:
        """Synthesizes creative brief and video audit telemetry into a 5-phase project IR."""
        dur = min(target_duration or self.target_duration, 29.5)
        aspect = target_aspect or self.target_aspect

        words = brief.split()
        hook_headline = " ".join(words[:5]) if words else "STOP SCROLLING"
        agitate_text = " ".join(words[5:12]) if len(words) > 5 else "The Old Manual Method Is Costing You Hours."
        climax_text = " ".join(words[12:20]) if len(words) > 12 else "Instant Automation With ContentAI."
        cta_text = "Follow For More Creator Secrets"

        # Construct compliant 5-Phase Short-Form Video IR
        project_ir = {
            "schemaVersion": "1.1.0",
            "projectId": f"reel_{abs(hash(brief)) % 1000000}",
            "title": f"Reel: {hook_headline}",
            "settings": {
                "width": 1080 if aspect == "9:16" else 1920,
                "height": 1920 if aspect == "9:16" else 1080,
                "fps": 30,
                "aspectRatio": aspect,
                "duration": dur,
                "backgroundColor": "#090D16"
            },
            "scenes": [
                {
                    "id": "scene_1_hook",
                    "name": "Phase 1: Hook (Pattern Interrupt)",
                    "start": 0.0,
                    "duration": 1.8,
                    "transition_out": "cut",
                    "layers": [
                        {
                            "id": "layer_hook_pill",
                            "type": "pill",
                            "content": hook_headline.upper(),
                            "x": 140,
                            "y": 260,
                            "style": {"bg_color": "#FFDF00", "text_color": "#111827", "corner_radius": 40}
                        }
                    ],
                    "foley_cues": [{"sound": "whoosh_slide", "timestamp_sec": 0.0, "volume": 0.8}]
                },
                {
                    "id": "scene_2_agitate",
                    "name": "Phase 2: Agitate (Pain Framing)",
                    "start": 1.8,
                    "duration": 3.2,
                    "transition_out": "cut",
                    "layers": [
                        {
                            "id": "layer_agitate_text",
                            "type": "text",
                            "content": agitate_text,
                            "x": 120,
                            "y": 1420,
                            "style": {"color": "#FFFFFF", "font_size": 48}
                        }
                    ],
                    "foley_cues": [{"sound": "sub_impact_heavy", "timestamp_sec": 1.8, "volume": 0.7}]
                },
                {
                    "id": "scene_3_solution",
                    "name": "Phase 3: Solution (Product / Concept)",
                    "start": 5.0,
                    "duration": 4.5,
                    "transition_out": "cut",
                    "layers": [
                        {
                            "id": "layer_solution_overlay",
                            "type": "pill",
                            "content": "THE 3-STEP SOLUTION",
                            "x": 140,
                            "y": 260,
                            "style": {"bg_color": "#22C55E", "text_color": "#FFFFFF", "corner_radius": 32}
                        }
                    ],
                    "foley_cues": [{"sound": "notification_ding", "timestamp_sec": 5.0, "volume": 0.8}]
                },
                {
                    "id": "scene_4_proof",
                    "name": "Phase 4: Social Proof / Demonstration",
                    "start": 9.5,
                    "duration": 5.0,
                    "transition_out": "cut",
                    "layers": [
                        {
                            "id": "layer_proof_text",
                            "type": "text",
                            "content": climax_text,
                            "x": 120,
                            "y": 1420,
                            "style": {"color": "#FFDF00", "font_size": 52}
                        }
                    ],
                    "foley_cues": [{"sound": "whoosh_slide", "timestamp_sec": 9.5, "volume": 0.8}]
                },
                {
                    "id": "scene_5_cta",
                    "name": "Phase 5: Call to Action (Next Step)",
                    "start": 14.5,
                    "duration": max(2.5, dur - 14.5),
                    "transition_out": "cut",
                    "layers": [
                        {
                            "id": "layer_cta_pill",
                            "type": "pill",
                            "content": cta_text.upper(),
                            "x": 140,
                            "y": 260,
                            "style": {"bg_color": "#FFDF00", "text_color": "#111827", "corner_radius": 40}
                        }
                    ],
                    "foley_cues": [{"sound": "notification_ding", "timestamp_sec": 14.5, "volume": 0.9}]
                }
            ],
            "audio": {
                "ducking_enabled": True,
                "ducking_amount_db": -14.0,
                "ebu_r128_target_lufs": -14.0
            }
        }
        return project_ir
