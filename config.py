"""
Central Configuration for ContentAI Independent Project.
Manages paths, storage directories, encryption keys, safe zones, and platform limits.
"""
from pathlib import Path
import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class ContentAISettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Core paths
    base_dir: Path = Path(__file__).resolve().parent
    storage_dir: Path = base_dir / "storage"
    assets_audio_dir: Path = base_dir / "assets" / "audio"
    accounts_dir: Path = storage_dir / "accounts"
    content_dir: Path = storage_dir / "content"
    music_dir: Path = storage_dir / "music"
    staged_dir: Path = storage_dir / "staged"
    published_dir: Path = storage_dir / "published"

    # Security
    secret_key: str = os.getenv("CONTENTAI_SECRET_KEY", "content_ai_default_master_secret_key_32b_hex!!")

    # Video rendering defaults
    target_width: int = 1080
    target_height: int = 1920
    default_aspect_ratio: str = "9:16"
    default_fps: int = 30
    use_nvenc: bool = os.getenv("CONTENTAI_USE_NVENC", "false").lower() in ("true", "1")
    max_shorts_duration_sec: int = 180  # YouTube Shorts 3-minute max support

    # Safe-zone coordinates (1080x1920)
    top_safe_margin: int = 220       # Below mobile status bar / notch
    bottom_safe_margin: int = 1540   # Instagram Reels bottom UI margin
    bottom_safe_margin_yt: int = 1440 # YouTube Shorts bottom subscription & title margin
    left_safe_margin: int = 100
    right_safe_margin: int = 900     # Clear of right-rail engagement buttons (IG)
    right_safe_margin_yt: int = 880  # Clear of right-rail engagement buttons (YouTube)

    # Postiz integration
    postiz_api_url: str = os.getenv("POSTIZ_API_URL", "http://localhost:3000")
    postiz_api_key: Optional[str] = os.getenv("POSTIZ_API_KEY", None)

    def init_directories(self) -> None:
        """Ensures all necessary storage directories exist."""
        for d in [self.storage_dir, self.accounts_dir, self.content_dir,
                 self.music_dir, self.staged_dir, self.published_dir]:
            d.mkdir(parents=True, exist_ok=True)
            gitkeep = d / ".gitkeep"
            if not gitkeep.exists() and d != self.storage_dir:
                gitkeep.touch()


settings = ContentAISettings()
settings.init_directories()
