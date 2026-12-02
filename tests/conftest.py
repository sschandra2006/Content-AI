"""
Pytest configuration and synthetic fixtures for ContentAI tests.
"""
import pytest
import tempfile
import shutil
import subprocess
from pathlib import Path

from content_ai.accounts.store import EncryptedAccountStore
from content_ai.accounts.manager import AccountManager
from content_ai.review.models import BatchManifest, StagedReelIR, ReelStatus


@pytest.fixture
def tmp_dir():
    """Provides an isolated temporary directory for test storage."""
    d = Path(tempfile.mkdtemp(prefix="content_ai_test_"))
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def temp_account_store(tmp_dir):
    """Provides an EncryptedAccountStore using an isolated JSON file."""
    store_file = tmp_dir / "test_accounts.enc.json"
    return EncryptedAccountStore(store_path=str(store_file))


@pytest.fixture
def account_mgr(temp_account_store):
    """Provides an AccountManager backed by isolated temporary storage."""
    return AccountManager(store=temp_account_store)


@pytest.fixture
def sample_manifest_path(tmp_dir):
    """Creates a temporary batch manifest for review gate testing."""
    manifest_file = tmp_dir / "batch_manifest.json"
    reels = [
        StagedReelIR(
            id="reel_01",
            title="SAFE ZONE SECRET",
            format_type="human_educational",
            video_path=str(tmp_dir / "reel_01.mp4"),
            duration_seconds=29.7,
            status=ReelStatus.PENDING_REVIEW,
            caption="Never place text outside safe zones! #tutorial",
            hashtags=["#videoediting", "#reels", "#tutorial"],
            target_platforms=["instagram", "tiktok"]
        ),
        StagedReelIR(
            id="reel_02",
            title="STOP LOSING VIEWS",
            format_type="human_educational",
            video_path=str(tmp_dir / "reel_02.mp4"),
            duration_seconds=15.0,
            status=ReelStatus.PENDING_REVIEW,
            caption="Why your reels get 0 views #creator",
            hashtags=["#views", "#growth"],
            target_platforms=["instagram"]
        )
    ]
    manifest = BatchManifest(
        batch_id="test_batch_001",
        total_reels=len(reels),
        staging_directory=str(tmp_dir),
        reels=reels
    )
    manifest_file.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
    return str(manifest_file)


@pytest.fixture(scope="session")
def synthetic_video_path(tmp_path_factory):
    """Generates a minimal 1-second 1080x1920 MP4 test video using ffmpeg."""
    out_dir = tmp_path_factory.mktemp("video_fixture")
    video_file = out_dir / "synth_1080x1920.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=black:s=1080x1920:d=1.5:r=30",
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-c:v", "libx264", "-t", "1.5", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest",
        str(video_file)
    ]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return str(video_file)
    except Exception:
        # If ffmpeg is unavailable, create a dummy file
        video_file.write_bytes(b"dummy_mp4_bytes")
        return str(video_file)
