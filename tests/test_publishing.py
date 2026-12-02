"""
Tests for ContentAI Publisher Dispatcher & Multi-Platform Queue Scheduler.
"""
import pytest
from unittest.mock import MagicMock
from content_ai.publishing.scheduler import PublisherDispatcher
from content_ai.accounts.manager import AccountManager
from content_ai.accounts.models import SocialPlatform
from content_ai.review.models import StagedReelIR, ReelStatus


def test_publish_unapproved_reel_raises_value_error(account_mgr: AccountManager):
    dispatcher = PublisherDispatcher(account_mgr=account_mgr)
    unapproved_reel = StagedReelIR(
        id="reel_unapproved",
        title="Unapproved Draft",
        format_type="human_educational",
        video_path="video.mp4",
        status=ReelStatus.PENDING_REVIEW
    )

    with pytest.raises(ValueError, match="Must be APPROVED"):
        dispatcher.publish_reel(unapproved_reel)


def test_publish_reel_no_account_available(account_mgr: AccountManager):
    dispatcher = PublisherDispatcher(account_mgr=account_mgr)
    reel = StagedReelIR(
        id="reel_approved_01",
        title="Approved Reel",
        format_type="human_educational",
        video_path="video.mp4",
        status=ReelStatus.APPROVED,
        target_platforms=["instagram"]
    )

    res = dispatcher.publish_reel(reel)
    assert res["reel_id"] == "reel_approved_01"
    assert len(res["results"]) == 1
    assert res["results"][0]["status"] == "SKIPPED_NO_ACTIVE_ACCOUNT"


def test_publish_reel_success(account_mgr: AccountManager):
    # Register active Instagram account
    acc = account_mgr.register_account(
        platform=SocialPlatform.INSTAGRAM,
        handle="@active_publisher",
        daily_limit=5
    )

    dispatcher = PublisherDispatcher(account_mgr=account_mgr)
    # Mock InstagramPublisher.publish to simulate external API success
    dispatcher.instagram_pub.publish = MagicMock(return_value={
        "status": "PUBLISHED",
        "post_id": "ig_post_999888",
        "url": "https://instagram.com/p/reel123"
    })

    reel = StagedReelIR(
        id="reel_approved_02",
        title="Safe Zone Secrets",
        format_type="human_educational",
        video_path="video.mp4",
        status=ReelStatus.APPROVED,
        target_platforms=["instagram"]
    )

    res = dispatcher.publish_reel(reel)
    assert res["reel_id"] == "reel_approved_02"
    assert len(res["results"]) == 1
    assert res["results"][0]["status"] == "PUBLISHED"
    assert res["results"][0]["post_id"] == "ig_post_999888"

    # Status must transition to PUBLISHED
    assert reel.status == ReelStatus.PUBLISHED

    # Daily count must be incremented
    updated_acc = account_mgr.get_account(acc.id)
    assert updated_acc.posts_published_today == 1
