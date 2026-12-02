"""Unit tests for live YouTube Shorts, Instagram Graph API, and Dispatcher routing."""
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

from content_ai.accounts.manager import AccountManager
from content_ai.accounts.models import SocialPlatform
from content_ai.publishing.instagram import InstagramPublisher
from content_ai.publishing.scheduler import PublisherDispatcher
from content_ai.publishing.youtube import YouTubeShortsPublisher
from content_ai.review.models import ReelStatus, StagedReelIR


def test_youtube_publisher_requires_tokens(account_mgr: AccountManager, tmp_path: Path):
    vid = tmp_path / "short.mp4"
    vid.write_bytes(b"mp4")
    acc = account_mgr.register_account(platform=SocialPlatform.YOUTUBE_SHORTS, handle="@dave_yt")
    pub = YouTubeShortsPublisher()
    with pytest.raises(ValueError, match="missing OAuth tokens"):
        pub.publish(str(vid), "Test Short", acc)


def test_youtube_publisher_uploads_with_shorts_tag(account_mgr: AccountManager, tmp_path: Path):
    vid = tmp_path / "short.mp4"
    vid.write_bytes(b"fake-video-bytes")
    acc = account_mgr.register_account(
        platform=SocialPlatform.YOUTUBE_SHORTS,
        handle="@dave_yt",
        access_token="tok_123",
        refresh_token="ref_456",
        api_key="cid",
        api_secret="csec",
    )

    mock_req = MagicMock()
    mock_req.next_chunk.return_value = (None, {"id": "yt_vid_999"})
    mock_yt = MagicMock()
    mock_yt.videos.return_value.insert.return_value = mock_req

    with patch("content_ai.publishing.youtube.build", return_value=mock_yt), \
         patch("content_ai.publishing.youtube.MediaFileUpload", return_value="media_obj"):
        pub = YouTubeShortsPublisher()
        res = pub.publish(str(vid), "Dave vs Grandma", acc, options={"privacy_status": "unlisted"})

    assert res["status"] == "SUCCESS"
    assert res["video_id"] == "yt_vid_999"
    assert res["permalink"] == "https://youtube.com/shorts/yt_vid_999"
    insert_kwargs = mock_yt.videos.return_value.insert.call_args.kwargs
    assert "#Shorts" in insert_kwargs["body"]["snippet"]["title"]
    assert insert_kwargs["body"]["status"]["privacyStatus"] == "unlisted"


def test_instagram_publisher_requires_token_and_ig_user_id(account_mgr: AccountManager, tmp_path: Path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"mp4")
    acc = account_mgr.register_account(platform=SocialPlatform.INSTAGRAM, handle="@dave_ig")
    pub = InstagramPublisher()
    with pytest.raises(ValueError, match="ig_user_id"):
        pub.publish(str(vid), "Caption", acc)


def test_instagram_publisher_resumable_upload_flow(account_mgr: AccountManager, tmp_path: Path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"reel-bytes")
    acc = account_mgr.register_account(
        platform=SocialPlatform.INSTAGRAM,
        handle="@dave_ig",
        access_token="ig_tok_abc",
        session_data={"ig_user_id": "17841400001"},
    )

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.post.side_effect = [
        MagicMock(json=lambda: {"id": "cont_1", "uri": "https://rupload.facebook.com/ig-api-upload/v21.0/cont_1"}),
        MagicMock(),
        MagicMock(json=lambda: {"id": "ig_media_777"}),
    ]
    mock_client.get.side_effect = [
        MagicMock(json=lambda: {"status_code": "FINISHED"}),
        MagicMock(is_success=True, json=lambda: {"permalink": "https://www.instagram.com/reel/ABC/"}),
    ]

    with patch("content_ai.publishing.instagram.httpx.Client", return_value=mock_client):
        res = InstagramPublisher().publish(str(vid), "Dave & Grandma!", acc)

    assert res["status"] == "SUCCESS"
    assert res["media_id"] == "ig_media_777"
    assert res["permalink"] == "https://www.instagram.com/reel/ABC/"


def test_dispatcher_routes_youtube_and_instagram(account_mgr: AccountManager, tmp_path: Path):
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"mp4")
    yt_acc = account_mgr.register_account(platform=SocialPlatform.YOUTUBE_SHORTS, handle="@yt_ch", access_token="t1")
    ig_acc = account_mgr.register_account(platform=SocialPlatform.INSTAGRAM, handle="@ig_ch", access_token="t2", session_data={"ig_user_id": "123"})

    dispatcher = PublisherDispatcher(account_mgr=account_mgr)
    dispatcher.youtube_pub.publish = MagicMock(return_value={"status": "SUCCESS", "platform": "youtube_shorts", "permalink": "https://youtube.com/shorts/x"})
    dispatcher.instagram_pub.publish = MagicMock(return_value={"status": "SUCCESS", "platform": "instagram", "permalink": "https://instagram.com/reel/y"})

    reel = StagedReelIR(
        id="r1",
        title="The Priority Queue Curse",
        video_path=str(vid),
        status=ReelStatus.APPROVED,
        target_platforms=["youtube_shorts", "instagram"],
    )
    res = dispatcher.publish_reel(reel)
    assert reel.status == ReelStatus.PUBLISHED
    assert len(res["results"]) == 2
    assert account_mgr.get_account(yt_acc.id).posts_published_today == 1
    assert account_mgr.get_account(ig_acc.id).posts_published_today == 1


def test_dispatcher_falls_back_to_postiz_when_configured(account_mgr: AccountManager, tmp_path: Path, monkeypatch):
    from config import settings
    monkeypatch.setattr(settings, "postiz_api_key", "postiz_secret_test")
    vid = tmp_path / "reel.mp4"
    vid.write_bytes(b"mp4")
    account_mgr.register_account(platform=SocialPlatform.YOUTUBE_SHORTS, handle="@yt_postiz", api_key="postiz")

    dispatcher = PublisherDispatcher(account_mgr=account_mgr)
    dispatcher.postiz_pub.publish = MagicMock(return_value={"status": "SUCCESS", "bridge": "postiz", "post_id": "pz_1"})
    reel = StagedReelIR(id="r2", title="Postiz Test", video_path=str(vid), status=ReelStatus.APPROVED, target_platforms=["youtube_shorts"])
    res = dispatcher.publish_reel(reel)
    assert res["results"][0]["bridge"] == "postiz"
    assert reel.status == ReelStatus.PUBLISHED
