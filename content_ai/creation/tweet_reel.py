"""
3-Tier Viral Tweet Card Reel Compositor for ContentAI.
Renders viral Twitter/X post reels with blurred ambient background,
custom verified tweet card, emotional hook, and comment section callout.
"""
from pathlib import Path
from typing import Optional, Dict, Any, List
import subprocess
import logging

from content_ai.creation.models import TweetCardMetadata

logger = logging.getLogger(__name__)


class TweetReelCompositor:
    """Hardware compositor for 3-tier Twitter/X glassmorphism viral reels."""

    def __init__(self, use_nvenc: bool = False):
        self.use_nvenc = use_nvenc

    def render_reel(
        self,
        video_clip_path: str,
        music_track_path: str,
        tweet_meta: TweetCardMetadata,
        output_mp4_path: str,
        duration: float = 29.7
    ) -> str:
        out_path = Path(output_mp4_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        encoder = (
            ["-c:v", "h264_nvenc", "-preset", "p5", "-b:v", "4000k"]
            if self.use_nvenc
            else ["-c:v", "libx264", "-preset", "fast", "-crf", "18"]
        )

        def _clean_drawtext(s: str) -> str:
            return s.replace(":", "\\:").replace("'", "").replace("%", "\\%")

        clean_h1 = _clean_drawtext(tweet_meta.hook_line_1)
        clean_h2 = _clean_drawtext(tweet_meta.hook_line_2)
        clean_name = _clean_drawtext(tweet_meta.display_name)
        clean_handle = _clean_drawtext(tweet_meta.handle)
        clean_time = _clean_drawtext(tweet_meta.timestamp)
        stats_str = _clean_drawtext(f"{tweet_meta.retweets_count} Retweets   {tweet_meta.quote_tweets_count} Quotes   {tweet_meta.likes_count} Likes")

        filtergraph = (
            "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[bg_blur];"
            "[bg_blur]drawbox=x=40:y=380:w=1000:h=1160:color=0x050811@0.92:t=fill[card_bg];"
            f"[card_bg]drawtext=text='{clean_name}':x=160:y=430:fontsize=38:fontcolor=white[card_name];"
            f"[card_name]drawtext=text='{clean_handle}':x=410:y=438:fontsize=28:fontcolor=0x8899a6[card_handle];"
            f"[card_handle]drawtext=text='{clean_h1}':x=80:y=520:fontsize=48:fontcolor=white[card_h1];"
            f"[card_h1]drawtext=text='{clean_h2}':x=80:y=580:fontsize=54:fontcolor=white[card_header];"
            "[0:v]scale=920:518:force_original_aspect_ratio=decrease,pad=920:518:(ow-iw)/2:(oh-ih)/2[main_clip];"
            "[card_header][main_clip]overlay=80:680[card_with_video];"
            f"[card_with_video]drawtext=text='{clean_time}':x=80:y=1270:fontsize=26:fontcolor=0x8899a6[with_time];"
            "[with_time]drawbox=x=80:y=1320:w=920:h=2:color=0x2f3336@0.6:t=fill[with_divider];"
            f"[with_divider]drawtext=text='{stats_str}':x=80:y=1350:fontsize=30:fontcolor=white[final_v];"
            "[1:a]loudnorm=I=-14:TP=-1.0:LRA=7[master_a]"
        )

        cmd = [
            "ffmpeg", "-y",
            "-stream_loop", "-1", "-i", str(video_clip_path),
            "-stream_loop", "-1", "-i", str(music_track_path),
            "-filter_complex", filtergraph,
            "-map", "[final_v]",
            "-map", "[master_a]",
            "-t", str(duration),
            *encoder,
            "-c:a", "aac", "-b:a", "192k",
            str(out_path)
        ]

        logger.info(f"Rendering Tweet Reel to {out_path}...")
        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            if self.use_nvenc:
                self.use_nvenc = False
                return self.render_reel(video_clip_path, music_track_path, tweet_meta, output_mp4_path, duration)
            raise RuntimeError(f"Tweet reel render failed: {e.stderr.decode('utf-8', errors='ignore')}") from e

        return str(out_path)
