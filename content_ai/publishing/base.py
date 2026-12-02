"""
Abstract Base Publisher for ContentAI Distribution.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

from content_ai.accounts.models import AccountProfile


class BasePublisher(ABC):
    """Abstract interface for social media publishing adapters."""

    @abstractmethod
    def publish(
        self,
        video_path: str,
        caption: str,
        account: AccountProfile,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Publishes a video to the specified account."""
        pass
