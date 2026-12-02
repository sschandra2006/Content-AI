"""
Multi-Account Publication Dispatcher & Queue Scheduler.
Routes approved reels to the optimal active accounts per platform.
"""
import logging
from typing import Any, Dict, Optional

from config import settings
from content_ai.accounts.manager import AccountManager
from content_ai.accounts.models import AccountProfile, SocialPlatform
from content_ai.publishing.instagram import InstagramPublisher
from content_ai.publishing.postiz import PostizPublisher
from content_ai.publishing.youtube import YouTubeShortsPublisher
from content_ai.review.models import ReelStatus, StagedReelIR

logger = logging.getLogger(__name__)


class PublisherDispatcher:
    """Orchestrates multi-account publishing across approved reels."""

    def __init__(self, account_mgr: Optional[AccountManager] = None):
        self.account_mgr = account_mgr or AccountManager()
        self.instagram_pub = InstagramPublisher()
        self.youtube_pub = YouTubeShortsPublisher()
        self.postiz_pub = PostizPublisher()

    def _select_publisher(
        self,
        platform: SocialPlatform,
        account: Optional[AccountProfile] = None,
        options: Optional[Dict[str, Any]] = None,
    ):
        use_postiz = bool((options or {}).get("bridge") == "postiz" or (account and account.credentials.api_key == "postiz"))
        if use_postiz and settings.postiz_api_key:
            return self.postiz_pub
        if platform == SocialPlatform.INSTAGRAM:
            return self.instagram_pub
        if platform == SocialPlatform.YOUTUBE_SHORTS:
            return self.youtube_pub
        return self.postiz_pub

    def publish_reel(self, reel: StagedReelIR, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Publishes an approved reel to target platforms using available accounts."""
        if reel.status != ReelStatus.APPROVED:
            raise ValueError(f"Cannot publish reel '{reel.id}' with status '{reel.status.value}'. Must be APPROVED.")

        results = []
        any_published = False

        for plt_name in reel.target_platforms:
            try:
                plt = SocialPlatform(plt_name)
            except Exception:
                continue

            account = self.account_mgr.get_active_account_for_platform(plt)
            if not account:
                results.append({
                    "platform": plt_name,
                    "status": "SKIPPED_NO_ACTIVE_ACCOUNT",
                    "reason": f"No active account available for {plt_name} with daily quota remaining.",
                })
                continue

            publisher = self._select_publisher(plt, account, options)
            try:
                full_caption = f"{reel.caption}\n\n{' '.join(reel.hashtags)}".strip() or reel.title
                if reel.content_type == "carousel" and reel.media_paths and plt == SocialPlatform.INSTAGRAM:
                    res = self.instagram_pub.publish_carousel(
                        slide_paths=reel.media_paths, caption=full_caption, account=account
                    )
                elif reel.content_type == "image_post" and reel.media_paths and plt == SocialPlatform.INSTAGRAM:
                    res = self.instagram_pub.publish_image(
                        image_path=reel.media_paths[0], caption=full_caption, account=account
                    )
                else:
                    pub_opts = dict(options or {})
                    pub_opts.setdefault("title", reel.title)
                    if reel.thumbnail_path:
                        pub_opts.setdefault("thumbnail_path", reel.thumbnail_path)
                    res = publisher.publish(
                        video_path=reel.video_path, caption=full_caption, account=account, options=pub_opts
                    )
                self.account_mgr.record_publication(account.id)
                if res.get("status") in ("SUCCESS", "PUBLISHED"):
                    any_published = True
                results.append(res)
            except Exception as e:
                results.append({
                    "platform": plt_name,
                    "account": account.handle,
                    "status": "ERROR",
                    "error": str(e),
                })

        if any_published:
            reel.status = ReelStatus.PUBLISHED
        return {"reel_id": reel.id, "results": results}
