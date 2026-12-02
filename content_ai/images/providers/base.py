"""
Abstract Image Provider Interface for ContentAI.
"""
from abc import ABC, abstractmethod
from typing import Tuple
from content_ai.images.models import SocialImageRequest


class AbstractImageProvider(ABC):
    """Abstract interface that all generative image backends must implement."""

    @abstractmethod
    def generate(self, request: SocialImageRequest, target_w: int, target_h: int) -> Tuple[bytes, str, float]:
        """
        Executes generation and returns (raw_bytes, mime_type, cost_usd).
        """
        pass
