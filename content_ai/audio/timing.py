"""
Audio Timing and Dynamic Conversational Prosody.
"""
import re


class AudioTimingDirector:
    """Manages conversational breath punctuation and speech timing."""

    COMMA_PAUSE_MS = 350
    PERIOD_PAUSE_MS = 750

    @classmethod
    def format_script(cls, text: str) -> str:
        if not text:
            return ""
        return " ".join(text.split())

    @classmethod
    def to_ssml(cls, text: str) -> str:
        ssml = re.sub(r",\s*", f', <break time="{cls.COMMA_PAUSE_MS}ms"/> ', text)
        ssml = re.sub(r"\.\s+", f'. <break time="{cls.PERIOD_PAUSE_MS}ms"/> ', ssml)
        return f"<speak>{ssml}</speak>"
