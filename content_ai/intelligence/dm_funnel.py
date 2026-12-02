"""
DM Keyword Funnel & CTA Generator.
Inspired by viral Instagram engagement patterns (@explainedbyruturaj, @jason_swet, @kallawaymarketing).

Generates high-converting single-word DM automation triggers ("Comment PLUGINS", "Comment IRIS"),
in-video kinetic callouts, caption copy, and ManyChat auto-response payloads to achieve
30%+ comment-to-like engagement ratios.
"""
from __future__ import annotations

import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class DMFunnelPackage:
    """Complete multi-channel DM automation trigger package."""
    keyword: str
    asset_name: str
    spoken_cta: str
    pill_text: str
    pill_overlay_box: Dict[str, int]
    caption_first_line: str
    caption_full: str
    manychat_trigger: Dict[str, Any]


class DMFunnelGenerator:
    """
    Automates the creation of high-velocity comment-to-DM triggers for Instagram, TikTok, and LinkedIn.
    """

    KEYWORD_MAPPINGS = {
        "claude": ("PLUGINS", "30 Claude Code Plugins List"),
        "ai": ("TOOLS", "Top AI Workflow Toolkit"),
        "marketing": ("STACK", "7-Figure Modern Content Stack"),
        "script": ("SCRIPT", "Short-Form Scriptwriting Blueprint"),
        "motion": ("MOTION", "Motion Design & Animation Roadmap"),
        "art": ("TAXONOMY", "Visual Art Direction Taxonomy Framework"),
        "hook": ("HOOK", "100+ Proven Viral Hook Templates"),
        "finance": ("CALC", "Financial Growth Model Spreadsheet"),
        "code": ("REPO", "Production GitHub Repository Source Code")
    }

    def generate(
        self,
        topic: str,
        custom_keyword: Optional[str] = None,
        custom_asset: Optional[str] = None,
        free_delivery: bool = True
    ) -> DMFunnelPackage:
        """
        Synthesizes a complete DM automation package from a topic or custom keyword.
        """
        clean_topic = topic.strip().lower()

        # Find best keyword match
        chosen_keyword = "SEND"
        chosen_asset = "Full Resource Guide"

        if custom_keyword:
            chosen_keyword = custom_keyword.strip().upper()
            chosen_asset = custom_asset or f"{chosen_keyword} Blueprint"
        else:
            for k, (kw, asset) in self.KEYWORD_MAPPINGS.items():
                if k in clean_topic:
                    chosen_keyword = kw
                    chosen_asset = asset
                    break
            if custom_asset:
                chosen_asset = custom_asset

        # 1. Spoken In-Video CTA (Final 3-5 seconds of speech)
        free_suffix = ", completely free." if free_delivery else "."
        spoken_cta = f"Comment '{chosen_keyword}' and I'll send you the {chosen_asset}{free_suffix}"

        # 2. On-screen Pill Graphic (Safe coordinates: centered, Y=1350px)
        pill_text = f"Comment \"{chosen_keyword}\" for the {chosen_asset}"
        pill_overlay_box = {
            "x1": 140,
            "y1": 1330,
            "x2": 880,
            "y2": 1430,
            "bg_color_hex": "#FFE600",
            "text_color_hex": "#111111",
            "corner_radius": 24
        }

        # 3. Caption Copy (1st line is pure CTA to hack Instagram comment preview)
        caption_first_line = f"Comment {chosen_keyword} and I'll DM you the {chosen_asset} 👇"
        caption_full = (
            f"{caption_first_line}\n\n"
            f"I spent weeks researching and compiling this so you don't have to waste time testing from scratch.\n\n"
            f"Here is what's included:\n"
            f"• Complete breakdown and links\n"
            f"• Step-by-step setup instructions\n"
            f"• The exact configurations used by the top 1% creators\n\n"
            f"Drop '{chosen_keyword}' in the comments and make sure you're following so the DM can go through!\n\n"
            f"#contentstrategy #aitools #creatoreconomy #growthhacking"
        )

        # 4. ManyChat / Zapier Webhook Payload
        manychat_trigger = {
            "trigger_type": "INSTAGRAM_COMMENT_KEYWORD",
            "match_rule": "CONTAINS_ANY_CASE",
            "trigger_keywords": [chosen_keyword, chosen_keyword.lower(), f"\"{chosen_keyword}\""],
            "dm_response_message": f"Hey! Here is the {chosen_asset} you requested: https://contentai.studio/resources/{chosen_keyword.lower()}",
            "auto_reply_public_comments": [
                f"Just sent you a DM with the {chosen_asset}! Check your inbox 🚀",
                f"Sent to your DMs! Let me know if you have any questions ✨",
                f"DM sent! Check your requests folder if it doesn't show up right away 📩"
            ]
        }

        return DMFunnelPackage(
            keyword=chosen_keyword,
            asset_name=chosen_asset,
            spoken_cta=spoken_cta,
            pill_text=pill_text,
            pill_overlay_box=pill_overlay_box,
            caption_first_line=caption_first_line,
            caption_full=caption_full,
            manychat_trigger=manychat_trigger
        )
