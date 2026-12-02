"""
Viral Hook Scorer & Algorithmic SEO Engine.
Inspired by Instagram Agent Skills & Claude SEO.

Evaluates title hooks against 7 viral retention formulas, predicts 3-second drop-off,
and generates platform-tailored SEO metadata and hashtag clusters for Instagram, TikTok, and YouTube.
"""
from __future__ import annotations

import re
from typing import Dict, List, Any, Tuple


class ViralHookScorer:
    """
    Evaluates video title hooks, predicts audience drop-off, and formats algorithmic SEO tags.
    """

    ARCHETYPES = {
        "contrarian": {
            "name": "Direct Contrarian",
            "patterns": [r"\bstop\b", r"\bdon'?t\b", r"\bnever\b", r"\bwrong\b", r"\blie\b", r"\bfake\b"],
            "base_score": 8.5,
            "dropoff_risk": 0.22
        },
        "curiosity_gap": {
            "name": "Curiosity Gap",
            "patterns": [r"\bsecret\b", r"\bnobody\b", r"\bhidden\b", r"\bwhat happens\b", r"\bthis is why\b"],
            "base_score": 8.2,
            "dropoff_risk": 0.25
        },
        "quantifiable_proof": {
            "name": "Quantifiable Proof",
            "patterns": [r"\d+\s*%", r"\$\s*\d+", r"\b\d+\s*(days|hours|months|steps|tools)\b"],
            "base_score": 8.8,
            "dropoff_risk": 0.18
        },
        "urgency_warning": {
            "name": "Urgency & Loss Aversion",
            "patterns": [r"\bwarning\b", r"\bbefore you\b", r"\bdelete\b", r"\balert\b", r"\bimmediately\b"],
            "base_score": 9.0,
            "dropoff_risk": 0.16
        },
        "insider_knowledge": {
            "name": "Insider Knowledge",
            "patterns": [r"\bhow to\b", r"\bframework\b", r"\bhack\b", r"\bblueprint\b", r"\bstrategy\b"],
            "base_score": 7.5,
            "dropoff_risk": 0.29
        }
    }

    POWER_WORDS = {
        "insane", "effortless", "instantly", "ultimate", "massive", "deadly",
        "brutal", "unreal", "genius", "unlimited", "free", "automatic"
    }

    def score_hook(self, hook_text: str) -> Dict[str, Any]:
        """
        Analyzes a hook headline and returns retention score (0-10), archetype, and suggestions.
        """
        text_clean = hook_text.strip()
        lower = text_clean.lower()
        matched_archetype = "general"
        archetype_name = "Standard Statement"
        score = 5.0
        predicted_dropoff = 0.42

        # Check archetypes
        for arc_key, arc in self.ARCHETYPES.items():
            for pat in arc["patterns"]:
                if re.search(pat, lower):
                    matched_archetype = arc_key
                    archetype_name = arc["name"]
                    score = arc["base_score"]
                    predicted_dropoff = arc["dropoff_risk"]
                    break
            if matched_archetype != "general":
                break

        # Check power words
        words = set(re.findall(r"\b\w+\b", lower))
        power_matches = words.intersection(self.POWER_WORDS)
        score += min(1.2, len(power_matches) * 0.4)

        # Character length penalty (ideal: 30-70 chars for vertical overlay)
        if len(text_clean) < 15:
            score -= 1.0
        elif len(text_clean) > 85:
            score -= 1.0

        # Uppercase emphasis bonus
        if any(w.isupper() and len(w) > 2 for w in text_clean.split()):
            score += 0.3

        final_score = round(max(1.0, min(10.0, score)), 1)
        dropoff_pct = round(predicted_dropoff * 100, 1)

        recommendations = []
        if final_score < 7.5:
            recommendations.append("Add a specific quantifiable metric (e.g., 'In 48 Hours', 'Saved $2,000').")
            recommendations.append("Frame the hook negatively or contrarian (e.g., 'Stop doing X' instead of 'How to do X').")
        if not power_matches:
            recommendations.append("Inject high-retention power words (e.g., 'Automatic', 'Brutal', 'Genius').")

        return {
            "hook": text_clean,
            "retention_score": final_score,
            "archetype": matched_archetype,
            "archetype_name": archetype_name,
            "estimated_dropoff_3s": f"{dropoff_pct}%",
            "passed_gauntlet": final_score >= 7.0,
            "recommendations": recommendations
        }

    def generate_seo_metadata(self, title_hook: str, topic: str = "ai_tech", platform: str = "instagram") -> Dict[str, Any]:
        """
        Generates algorithmic titles, description copy, and hashtag clusters.
        """
        clean_title = title_hook.strip()

        hashtags_map = {
            "instagram": [
                "#ai", "#creatoreconomy", "#productivity", "#techhacks",
                "#automation", "#reelsgrowth", "#videotips", "#contentstrategy"
            ],
            "tiktok": [
                "#fyp", "#techtok", "#aitools", "#lifehack",
                "#edutok", "#automation", "#viralvideo"
            ],
            "youtube": [
                "#Shorts", "#AI", "#Tech", "#Productivity",
                "#Tutorial", "#Workflow", "#Automation"
            ]
        }

        tags = hashtags_map.get(platform.lower(), hashtags_map["instagram"])

        # Create structured description
        description = (
            f"{clean_title}\n\n"
            f"Here is exactly what you need to know about {topic.replace('_', ' ')}.\n"
            f"Save this reel so you don't forget this framework.\n\n"
            f"Drop a comment below with your thoughts!\n\n"
            f"{' '.join(tags[:6])}"
        )

        return {
            "platform": platform,
            "seo_title": clean_title,
            "description": description,
            "hashtags": tags,
            "keyword_cluster": [topic, "automation", "workflow", "viral short", "retention"]
        }
