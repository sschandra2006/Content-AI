"""
Media Ingestion & yt-dlp Download Pipeline.
Inspired by yt-dlp and Open Montage.

Downloads background music, sound effects, and reference B-roll from YouTube,
TikTok, Instagram, or direct URLs, placing them directly into ContentAI storage.
"""
from __future__ import annotations

import subprocess
import shutil
import re
from pathlib import Path
from typing import Dict, Any, Optional
import httpx

from config import settings


class MediaIngestionPipeline:
    """
    Manages automated media downloading via yt-dlp binary with HTTP streaming fallback.
    """

    def __init__(self, storage_dir: Optional[Path] = None):
        self.storage_dir = (storage_dir or settings.storage_dir).resolve()
        self.content_dir = self.storage_dir / "content"
        self.music_dir = self.storage_dir / "music"
        self.content_dir.mkdir(parents=True, exist_ok=True)
        self.music_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def is_ytdlp_available() -> bool:
        """Checks if yt-dlp binary is present in system PATH."""
        return shutil.which("yt-dlp") is not None

    def _sanitize_filename(self, name: str) -> str:
        """Cleans filename for safe filesystem persistence."""
        clean = re.sub(r'[\\/*?:"<>|]', "", name).strip().replace(" ", "_")
        return clean[:80] if clean else "downloaded_media"

    def download_audio(self, url: str, output_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Downloads audio from URL (YouTube/TikTok/SoundCloud/Direct) into storage/music/.
        """
        target_name = self._sanitize_filename(output_name or "scraped_audio")
        output_path = self.music_dir / f"{target_name}.mp3"

        if self.is_ytdlp_available():
            cmd = [
                "yt-dlp",
                "--extract-audio",
                "--audio-format", "mp3",
                "--audio-quality", "0",
                "-o", str(self.music_dir / f"{target_name}.%(ext)s"),
                url
            ]
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                if proc.returncode == 0:
                    # Find created file
                    for ext in [".mp3", ".m4a", ".wav", ".opus"]:
                        candidate = self.music_dir / f"{target_name}{ext}"
                        if candidate.exists():
                            return {
                                "status": "SUCCESS",
                                "method": "yt-dlp",
                                "path": str(candidate),
                                "url": url
                            }
            except Exception as e:
                pass  # Fallback to direct HTTP stream if applicable

        # Direct HTTP Stream Fallback (for direct MP3 links)
        if url.startswith("http://") or url.startswith("https://"):
            try:
                with httpx.Client(timeout=30.0, follow_redirects=True) as client:
                    resp = client.get(url)
                    if resp.status_code == 200:
                        output_path.write_bytes(resp.content)
                        return {
                            "status": "SUCCESS",
                            "method": "httpx_direct",
                            "path": str(output_path),
                            "url": url
                        }
            except Exception as err:
                return {"status": "ERROR", "error": f"Download failed: {err}", "url": url}

        return {"status": "ERROR", "error": "yt-dlp not found and direct download failed", "url": url}

    def download_video(self, url: str, output_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Downloads video (YouTube Shorts, Instagram Reel, TikTok) into storage/content/.
        """
        target_name = self._sanitize_filename(output_name or "scraped_broll")
        output_path = self.content_dir / f"{target_name}.mp4"

        if self.is_ytdlp_available():
            cmd = [
                "yt-dlp",
                "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "-o", str(output_path),
                url
            ]
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
                if proc.returncode == 0 and output_path.exists():
                    return {
                        "status": "SUCCESS",
                        "method": "yt-dlp",
                        "path": str(output_path),
                        "url": url
                    }
            except Exception as e:
                pass

        # Direct HTTP Stream Fallback
        if url.startswith("http://") or url.startswith("https://"):
            try:
                with httpx.Client(timeout=45.0, follow_redirects=True) as client:
                    resp = client.get(url)
                    if resp.status_code == 200:
                        output_path.write_bytes(resp.content)
                        return {
                            "status": "SUCCESS",
                            "method": "httpx_direct",
                            "path": str(output_path),
                            "url": url
                        }
            except Exception as err:
                return {"status": "ERROR", "error": f"Video download failed: {err}", "url": url}

        return {"status": "ERROR", "error": "yt-dlp not found and direct download failed", "url": url}
