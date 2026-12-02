"""
Cinematography & Motion Design Shot Recipes for ContentAI.
Provides programmatic shot cards across all visual format archetypes:
Human educational, code diffs, KPI odometers, UI cursor ripples, and paper tears.
"""
from typing import Dict, Any, List


class ShotcraftCatalog:
    """Catalog of programmatic cinematography recipes."""

    RECIPES = {
        "hero_punch_in": {
            "name": "Hero Punch-In",
            "camera_motion": "Rapid 1.18x zoom-in anchored on focal subject",
            "duration": 1.8,
            "transition": "cut",
            "ffmpeg_filter": "zoompan=z=1.18:d=1:x='iw/2-(iw/zoom/2)':y='ih*0.35-(ih/zoom*0.35)'",
            "foley": "whoosh_slide"
        },
        "human_safezone_sweep": {
            "name": "Human Safe-Zone Sweep",
            "camera_motion": "Smooth 1.15x camera zoompan with translucent green box reveal",
            "duration": 3.0,
            "transition": "fade_alpha",
            "ffmpeg_filter": "zoompan=z=1.15:d=1:x='iw/2-(iw/zoom/2)':y='ih*0.35-(ih/zoom*0.35)'",
            "foley": "whoosh_slide"
        },
        "human_dashed_guide_scan": {
            "name": "Human Dashed Guide Scan",
            "camera_motion": "Horizontal scanning dashed guidelines with glowing boundary bead",
            "duration": 2.5,
            "transition": "linear_scan",
            "ffmpeg_filter": "curves=all='0/0 0.5/0.52 1/1'",
            "foley": "notification_ding"
        },
        "code_diff_wipe": {
            "name": "Code Diff Wipe",
            "camera_motion": "Vertical split comparing red removed vs green added syntax lines",
            "duration": 2.2,
            "transition": "terminal_cursor_wipe",
            "ffmpeg_filter": "eq=contrast=1.2:saturation=1.05",
            "foley": "sub_impact_heavy"
        },
        "metric_odometer_pop": {
            "name": "Metric Odometer Pop",
            "camera_motion": "Numerical ticker accelerating from 0 to target milestone",
            "duration": 2.0,
            "transition": "pop_spring",
            "ffmpeg_filter": "curves=all='0/0 0.5/0.55 1/1'",
            "foley": "sub_impact_heavy"
        },
        "ui_cursor_ripple": {
            "name": "UI Cursor Ripple",
            "camera_motion": "Smooth pan-and-scan camera following animated cursor click",
            "duration": 2.4,
            "transition": "ripple_expand",
            "ffmpeg_filter": "zoompan=z=1.2:d=1:x='iw*0.4':y='ih*0.4'",
            "foley": "notification_ding"
        },
        "broll_newspaper_rip": {
            "name": "B-Roll Newspaper Rip",
            "camera_motion": "Organic torn paper transition revealing historical archive footage",
            "duration": 1.6,
            "transition": "tear_wipe",
            "ffmpeg_filter": "boxblur=1:1",
            "foley": "whoosh_slide"
        }
    }

    @classmethod
    def get_recipe(cls, recipe_key: str) -> Dict[str, Any]:
        return cls.RECIPES.get(recipe_key, cls.RECIPES["hero_punch_in"])
