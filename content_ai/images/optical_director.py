"""
Optical Prompt Director for Social Media Imagery in ContentAI.
Enriches naive user briefs with camera optics, studio lighting physics,
and negative space composition to banish the "AI plastic sheen" from feed images.
"""
from typing import Optional, Dict, Any


class OpticalPromptDirector:
    """Transforms raw text prompts into photorealistic optical briefs for social posts."""

    FOCAL_PRESETS = {
        "product_macro": "shot on Hasselblad H6D-100c with HC 100mm f/2.2 lens at f/4.0, shallow depth of field, creamy bokeh",
        "portrait": "shot on Sony A7R V with G-Master 85mm f/1.4 lens at f/2.0, authentic skin micro-texture, fine pores",
        "lifestyle": "shot on Leica M11 with Summilux 35mm f/1.4 lens at f/2.8, dynamic candid angle, crisp realism",
        "creator_workspace": "shot on Canon EOS R5 with RF 28-70mm f/2.0 lens, balanced interior ambience, razor sharp"
    }

    LIGHTING_PRESETS = {
        "commercial_studio": "Lighting: Profoto softbox key light at 45 degrees, subtle cyan rim light on contours, black negative fill",
        "warm_golden": "Lighting: warm late-afternoon sunlight (3200K) casting soft elongated directional shadows and warm highlight bloom",
        "cyber_neon": "Lighting: dual-tone electric magenta and cyan ambient neon spill, deep dark shadows",
        "clean_diffused": "Lighting: expansive overhead diffused dual-bank softbox, zero harsh glare, crisp balanced luminosity"
    }

    DEFAULT_NEGATIVE_PROMPT = (
        "plastic skin, airbrushed, 3d render, CGI, glossy, waxy sheen, doll-like, "
        "mutated hands, missing fingers, extra limbs, floating object, text artifacts, watermark, lowres, oversaturated, cartoon"
    )

    @classmethod
    def get_negative_prompt(cls, style: str = "photorealistic") -> str:
        """Returns standard anti-slop negative prompt constraints for social feeds."""
        if style in ["vector", "minimalist", "illustration"]:
            return "photographic, raster noise, 3d render, blurry edges, pixelated, harsh shadows"
        return cls.DEFAULT_NEGATIVE_PROMPT

    # Convenience alias
    build_negative_prompt = get_negative_prompt

    @classmethod
    def expand_prompt(
        cls,
        raw_prompt: str,
        style: str = "photorealistic",
        preset_type: str = "creator_workspace",
        lighting_type: str = "commercial_studio",
        reserve_negative_space: bool = True
    ) -> str:
        """Expands raw user prompt with physical optics, studio lighting, and negative space geometry."""
        if style in ["vector", "minimalist", "illustration"]:
            return (
                f"{raw_prompt}. High-end mathematical clean vector graphic, flat 2D bezier paths, "
                f"crisp minimal geometry, modern corporate tech aesthetic, zero raster noise."
            )

        optics = cls.FOCAL_PRESETS.get(preset_type, cls.FOCAL_PRESETS["creator_workspace"])
        lighting = cls.LIGHTING_PRESETS.get(lighting_type, cls.LIGHTING_PRESETS["commercial_studio"])

        neg_space = ""
        if reserve_negative_space:
            neg_space = (
                " Composition: commercial rule of thirds with 50% clean uncluttered negative space "
                "specifically reserved for headline typography overlays, focal subject anchored to side."
            )

        return f"{raw_prompt}. {optics}. {lighting}.{neg_space} Highest visual fidelity, professional editorial photography."
