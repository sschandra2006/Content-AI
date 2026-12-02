"""
Motion Template Registry & Variable Hydrator for ContentAI.
Provides pre-designed high-converting motion ad archetypes adhering to the 5-phase funnel:
- Direct-Response Flash Sale (<20s)
- SaaS Product Launch & Feature Blitz (<25s)
- Artisan Craft Showcase (<22s)
- Tech Minimalist & Code Velocity (<20s)
- Kinetic Velocity & Downbeat Reel (<15s)
- B2B SaaS Metric Explainer (<24s)
- Bento Split-Screen Comparative Mosaic (<18s)
- Viral Reaction & Dual Commentary (<20s)
"""
from typing import Dict, Any, List, Optional
from content_ai.motion.models import (
    MotionProjectIR, MotionScene, MotionLayer, LayerAnimation, FoleyCue, ProjectSettings
)


class MotionTemplateRegistry:
    """Pre-configured ad blueprints hydrated with custom copy and brand tokens."""

    TEMPLATES: Dict[str, Dict[str, Any]] = {
        "flash_sale": {
            "name": "Direct-Response Flash Sale",
            "aspect_ratio": "9:16",
            "duration": 18.0,
            "description": "High-urgency promotional ad with 1.8s punchy hook, feature blitz, and discount CTA.",
            "default_vars": {
                "hook_title": "WAIT. STOP SCROLLING.",
                "hook_subtitle": "This 48-Hour Secret Drops Right Now",
                "problem": "Tired of overpaying for generic quality?",
                "solution": "Meet the Handcrafted Pure Standard",
                "features": ["100% Organic", "Zero Fillers", "Overnight Chilled Delivery"],
                "cta_text": "CLAIM 40% OFF TODAY",
                "cta_url": "creator.store/deal"
            }
        },
        "saas_launch": {
            "name": "SaaS Product Launch & Velocity",
            "aspect_ratio": "9:16",
            "duration": 22.0,
            "description": "Sleek product walkthrough with dark mode bento cards, UI popouts, and metric milestones.",
            "default_vars": {
                "hook_title": "The Old Way of Video Editing is Dead",
                "hook_subtitle": "Meet ContentAI: Autonomous Multi-Account Studio",
                "problem": "Manual editing and posting takes 20 hours a week.",
                "solution": "Autonomous AI Director with Word-Sync Subtitles",
                "features": ["Sub-Second Rendering", "EBU R128 Audio", "Zero Safe-Zone Breaches"],
                "cta_text": "START CREATING FREE",
                "cta_url": "contentai.dev"
            }
        },
        "artisan_showcase": {
            "name": "Artisan Craft & Heritage Showcase",
            "aspect_ratio": "9:16",
            "duration": 20.0,
            "description": "Organic, warm editorial pace for luxury food, artisan products, and handcrafted retail.",
            "default_vars": {
                "hook_title": "Purity You Can Feel",
                "hook_subtitle": "Handcrafted Excellence In Small Batches",
                "problem": "Mass-produced factory alternatives lack soul.",
                "solution": "Pure Sustainable Craftsmanship",
                "features": ["Single-Origin", "Cold-Pressed", "Lab-Certified Pure"],
                "cta_text": "ORDER FARM-FRESH TODAY",
                "cta_url": "artisan.co/order"
            }
        },
        "tech_minimalist": {
            "name": "Tech Minimalist & Code Velocity",
            "aspect_ratio": "9:16",
            "duration": 20.0,
            "description": "Monospaced code aesthetics, dark obsidian surface, glowing cyan accents, and terminal punch-ins.",
            "default_vars": {
                "hook_title": "$ content-ai compile --prod",
                "hook_subtitle": "Sub-Second Deterministic Video Rendering",
                "problem": "Video editors struggle with manual subtitle alignment.",
                "solution": "Automated Vector Pills and Karaoke ASS Subtitles",
                "features": ["NVENC Hardware Acceleration", "EBU R128 Loudness", "AES-128 Account Store"],
                "cta_text": "DEPLOY IN 1 MINUTE",
                "cta_url": "github.com/content-ai"
            }
        },
        "kinetic_velocity": {
            "name": "Kinetic Velocity & High-Impact Beat",
            "aspect_ratio": "9:16",
            "duration": 15.0,
            "description": "Ultra-fast pacing, high-contrast neon typography, 1.20x punch-ins on every downbeat.",
            "default_vars": {
                "hook_title": "THIS CHANGES EVERYTHING",
                "hook_subtitle": "Stop Wasting 4 Hours on Reels",
                "problem": "Manual editing kills creative velocity.",
                "solution": "Convert Ideas to Viral Reels in Seconds",
                "features": ["Word-Sync Captions", "Auto-Safe Zones", "Instant Multi-Account Post"],
                "cta_text": "CREATE YOUR REEL NOW",
                "cta_url": "contentai.dev/reel"
            }
        },
        "b2b_explainer": {
            "name": "B2B SaaS Metric Explainer",
            "aspect_ratio": "9:16",
            "duration": 24.0,
            "description": "High-retention persuasion arc with KPI metric popouts and before-and-after traction curves.",
            "default_vars": {
                "hook_title": "Scale Social Video Operations 10x",
                "hook_subtitle": "From Chaotic Production to Sovereign Perfection",
                "problem": "Agencies charge $5,000/mo for simple short-form reels.",
                "solution": "In-House Autonomous Video Studio",
                "features": ["340% View Growth", "Zero Fluff", "Full Self-Hostable"],
                "cta_text": "BOOK FOUNDER CALL",
                "cta_url": "contentai.dev/demo"
            }
        },
        "split_screen_mosaic": {
            "name": "Bento Split-Screen Comparative Mosaic",
            "aspect_ratio": "9:16",
            "duration": 18.0,
            "description": "3-panel synchronized Bento Grid showing product demo, talking head, and live metrics simultaneously.",
            "default_vars": {
                "hook_title": "THE ALL-IN-ONE SOLUTION",
                "hook_subtitle": "Watch It Work in Real Time",
                "problem": "Too many disconnected social media tools.",
                "solution": "One Sovereign ContentAI Studio",
                "features": ["Synchronized Multi-Cam", "Dynamic Bento Grid", "EBU R128 Audio"],
                "cta_text": "EXPLORE THE STUDIO",
                "cta_url": "contentai.dev/studio"
            }
        },
        "viral_reaction": {
            "name": "Viral Reaction & Dual Commentary",
            "aspect_ratio": "9:16",
            "duration": 20.0,
            "description": "Top subject commentary paired with bottom full-width viral footage or screen demonstration.",
            "default_vars": {
                "hook_title": "I DID NOT EXPECT THIS",
                "hook_subtitle": "Watch Until The End",
                "problem": "Most creators miss this exact detail.",
                "solution": "Here Is What Actually Happened",
                "features": ["Real-Time Reaction", "High-Contrast Overlay", "Punchy Sound Design"],
                "cta_text": "DROP A COMMENT BELOW",
                "cta_url": "contentai.dev"
            }
        }
    }

    @classmethod
    def list_templates(cls) -> List[Dict[str, Any]]:
        """Lists available template identifiers and summaries."""
        return [
            {
                "id": tid,
                "name": t["name"],
                "aspect_ratio": t["aspect_ratio"],
                "duration": t["duration"],
                "description": t["description"]
            }
            for tid, t in cls.TEMPLATES.items()
        ]

    @classmethod
    def hydrate_template(
        cls,
        template_id: str,
        custom_vars: Optional[Dict[str, Any]] = None,
        duration: Optional[float] = None
    ) -> Dict[str, Any]:
        """Hydrates a template blueprint into a complete MotionProjectIR specification."""
        tpl = cls.TEMPLATES.get(template_id, cls.TEMPLATES["kinetic_velocity"])
        v = dict(tpl["default_vars"])
        if custom_vars:
            v.update(custom_vars)

        dur = duration or tpl["duration"]
        p_dur = dur / 5.0

        project_ir = {
            "schemaVersion": "1.1.0",
            "projectId": f"proj_{template_id}_{abs(hash(str(v))) % 100000}",
            "title": v.get("hook_title", "Viral Reel"),
            "settings": {
                "width": 1080,
                "height": 1920,
                "fps": 30,
                "aspectRatio": "9:16",
                "duration": dur,
                "backgroundColor": "#090D16"
            },
            "scenes": [
                {
                    "id": "scene_1_hook",
                    "name": "Phase 1: Hook",
                    "start": 0.0,
                    "duration": round(min(1.8, p_dur), 2),
                    "layers": [
                        {
                            "id": "l_hook",
                            "type": "pill",
                            "content": v.get("hook_title", "STOP SCROLLING"),
                            "x": 140,
                            "y": 260,
                            "style": {"bg_color": "#FFDF00", "text_color": "#111827", "corner_radius": 40}
                        }
                    ],
                    "foley_cues": [{"sound": "whoosh_slide", "timestamp_sec": 0.0, "volume": 0.8}]
                },
                {
                    "id": "scene_2_problem",
                    "name": "Phase 2: Agitate",
                    "start": round(min(1.8, p_dur), 2),
                    "duration": round(p_dur * 1.1, 2),
                    "layers": [
                        {
                            "id": "l_problem",
                            "type": "text",
                            "content": v.get("problem", "Tired of slow tools?"),
                            "x": 120,
                            "y": 1420,
                            "style": {"color": "#FFFFFF", "font_size": 48}
                        }
                    ],
                    "foley_cues": [{"sound": "sub_impact_heavy", "timestamp_sec": round(min(1.8, p_dur), 2), "volume": 0.7}]
                },
                {
                    "id": "scene_3_solution",
                    "name": "Phase 3: Solution",
                    "start": round(min(1.8, p_dur) + p_dur * 1.1, 2),
                    "duration": round(p_dur * 1.1, 2),
                    "layers": [
                        {
                            "id": "l_solution",
                            "type": "pill",
                            "content": v.get("solution", "ContentAI Automation"),
                            "x": 140,
                            "y": 260,
                            "style": {"bg_color": "#22C55E", "text_color": "#FFFFFF", "corner_radius": 32}
                        }
                    ],
                    "foley_cues": [{"sound": "notification_ding", "timestamp_sec": round(min(1.8, p_dur) + p_dur * 1.1, 2), "volume": 0.8}]
                },
                {
                    "id": "scene_4_features",
                    "name": "Phase 4: Climax & Features",
                    "start": round(min(1.8, p_dur) + p_dur * 2.2, 2),
                    "duration": round(p_dur * 1.0, 2),
                    "layers": [
                        {
                            "id": "l_feat",
                            "type": "text",
                            "content": " • ".join(v.get("features", ["Instant", "Pure", "Auto"])),
                            "x": 120,
                            "y": 1420,
                            "style": {"color": "#FFDF00", "font_size": 44}
                        }
                    ],
                    "foley_cues": [{"sound": "whoosh_slide", "timestamp_sec": round(min(1.8, p_dur) + p_dur * 2.2, 2), "volume": 0.8}]
                },
                {
                    "id": "scene_5_cta",
                    "name": "Phase 5: Call to Action",
                    "start": round(min(1.8, p_dur) + p_dur * 3.2, 2),
                    "duration": round(dur - (min(1.8, p_dur) + p_dur * 3.2), 2),
                    "layers": [
                        {
                            "id": "l_cta",
                            "type": "pill",
                            "content": v.get("cta_text", "FOLLOW FOR MORE"),
                            "x": 140,
                            "y": 260,
                            "style": {"bg_color": "#FFDF00", "text_color": "#111827", "corner_radius": 40}
                        }
                    ],
                    "foley_cues": [{"sound": "notification_ding", "timestamp_sec": round(min(1.8, p_dur) + p_dur * 3.2, 2), "volume": 0.9}]
                }
            ],
            "audio": {
                "ducking_enabled": True,
                "ducking_amount_db": -14.0,
                "ebu_r128_target_lufs": -14.0
            }
        }
        return project_ir
