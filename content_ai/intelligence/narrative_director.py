"""
13 Short-Form Narrative Formats Engine.
Synthesizes high-retention hooks and story beat breakdowns across the 3 Hero Buckets:
Storytelling, Application, and Tactical Education.
"""
from typing import Dict, Any, List

HERO_BUCKET_STORYTELLING = "Storytelling"
HERO_BUCKET_APPLICATION = "Application"
HERO_BUCKET_TACTICAL_EDUCATION = "Tactical Education"

FORMAT_SPECIFICATIONS = {
    "tutorial": {
        "hero_bucket": HERO_BUCKET_TACTICAL_EDUCATION,
        "name": "Sequential Step Tutorial",
        "description": "Step-by-step 1-then-2-then-3 execution showing exact technique.",
        "effort_score": 7.0
    },
    "breakdown": {
        "hero_bucket": HERO_BUCKET_TACTICAL_EDUCATION,
        "name": "Deconstructive Breakdown",
        "description": "Forensic breakdown dissecting why something succeeded or failed.",
        "effort_score": 6.5
    },
    "listicle": {
        "hero_bucket": HERO_BUCKET_TACTICAL_EDUCATION,
        "name": "Categorical Listicle",
        "description": "Rapid parallel items (1 or 2 or 3).",
        "effort_score": 2.0
    },
    "case_study": {
        "hero_bucket": HERO_BUCKET_APPLICATION,
        "name": "Case Study / Proof",
        "description": "How [X] achieved [Y] in [Z way] with key insights.",
        "effort_score": 8.5
    },
    "hero_journey": {
        "hero_bucket": HERO_BUCKET_STORYTELLING,
        "name": "Hero's Journey Arc",
        "description": "Transformation narrative: Struggle -> Revelation -> Victory.",
        "effort_score": 8.0
    }
}


class NarrativeDirector:
    """Plans high-converting narrative structures for short-form video."""

    @classmethod
    def get_format(cls, format_key: str) -> Dict[str, Any]:
        return FORMAT_SPECIFICATIONS.get(format_key, FORMAT_SPECIFICATIONS["tutorial"])

    @classmethod
    def list_formats(cls) -> List[Dict[str, Any]]:
        return [{"id": k, **v} for k, v in FORMAT_SPECIFICATIONS.items()]
