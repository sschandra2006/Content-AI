"""
Procedural Meme Generator & Reaction Cutaway Engine for ContentAI.
Generates safe-zone-compliant meme cards/stickers and splices reaction meme cutaways
into short-form video timelines based on narrative emotional triggers.
"""
from __future__ import annotations

import re
import subprocess
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont

from config import settings


class MemeArchetypeCatalog:
    """Built-in library of high-retention short-form reaction meme archetypes."""

    ARCHETYPES: Dict[str, Dict[str, Any]] = {
        "wait_what": {
            "name": "Wait, What?!",
            "category": "shock",
            "description": "Sudden confusion, surreal glitch, or impossible play",
            "trigger_keywords": ["what", "wait", "huh", "glitch", "impossible", "weird", "hack", "how", "unreal"],
            "recommended_sfx": "vine_boom.mp3",
            "default_caption": "WAIT... WHAT JUST HAPPENED?! 💀",
            "accent_color": (239, 68, 68),  # Red
            "duration": 1.2
        },
        "emotional_damage": {
            "name": "Emotional Damage",
            "category": "blunder",
            "description": "Brutal blunder, severe roast, or devastating counter-attack",
            "trigger_keywords": ["blunder", "damage", "destroyed", "roast", "lost", "fail", "defeat", "disaster", "terrible"],
            "recommended_sfx": "emotional_damage.mp3",
            "default_caption": "EMOTIONAL DAMAGE 💔",
            "accent_color": (249, 115, 22),  # Orange
            "duration": 1.4
        },
        "gigachad_sigma": {
            "name": "Gigachad / Sigma Rule",
            "category": "flex",
            "description": "Calculated sacrifice, genius outplay, or ice-cold victory",
            "trigger_keywords": ["brilliant", "genius", "gigachad", "sigma", "calculated", "king", "win", "legend", "cold"],
            "recommended_sfx": "sigma_phonk_drop.mp3",
            "default_caption": "HE DIDN'T EVEN FLINCH 🗿",
            "accent_color": (168, 85, 247),  # Purple
            "duration": 1.5
        },
        "gta_wasted": {
            "name": "GTA Wasted",
            "category": "elimination",
            "description": "Player eliminated, falling into void, or fatal blunder",
            "trigger_keywords": ["wasted", "eliminated", "dead", "void", "trapped", "freeze", "banned", "caught", "killed"],
            "recommended_sfx": "gta_wasted.mp3",
            "default_caption": "WASTED 🛑",
            "accent_color": (185, 28, 28),  # Dark Red
            "duration": 1.8
        },
        "to_be_continued": {
            "name": "To Be Continued (JoJo)",
            "category": "cliffhanger",
            "description": "Freeze right before impact or unexpected plot twist",
            "trigger_keywords": ["cliffhanger", "before", "sudden", "seconds", "watch", "danger", "warning", "caught"],
            "recommended_sfx": "roundabout_riff.mp3",
            "default_caption": "<= TO BE CONTINUED",
            "accent_color": (234, 179, 8),  # Yellow
            "duration": 1.6
        },
        "brain_melt": {
            "name": "Brain Melt / 200 IQ",
            "category": "strategy",
            "description": "Deep chess calculation, complex rule exploit, or theory breakdown",
            "trigger_keywords": ["iq", "galaxy", "brain", "calculation", "theory", "secret", "trap", "tactic"],
            "recommended_sfx": "galaxy_brain_chime.mp3",
            "default_caption": "200 IQ GALAXY BRAIN 🧠",
            "accent_color": (59, 130, 246),  # Blue
            "duration": 1.5
        },
        "skull_bruh": {
            "name": "Skull / Bruh Moment",
            "category": "comedy",
            "description": "Absurd game physics, noob mistakes, or awkward silence",
            "trigger_keywords": ["bruh", "skull", "bro", "clown", "goofy", "silly", "speed", "slowest", "ridiculous"],
            "recommended_sfx": "bruh_sound_effect.mp3",
            "default_caption": "BRO REALLY THOUGHT 💀😭",
            "accent_color": (250, 204, 21),  # Yellow-Amber
            "duration": 1.2
        }
    }

    @classmethod
    def list_archetypes(cls) -> List[Dict[str, Any]]:
        """Returns all registered archetype definitions."""
        return [{"id": k, **v} for k, v in cls.ARCHETYPES.items()]

    @classmethod
    def match_transcript_text(cls, text: str) -> Optional[Dict[str, Any]]:
        """Finds the most relevant meme archetype for a given text snippet."""
        clean = text.lower()
        words = set(re.findall(r"\b\w+\b", clean))

        best_match = None
        highest_score = 0

        for arc_id, arc in cls.ARCHETYPES.items():
            overlap = words.intersection(set(arc["trigger_keywords"]))
            score = len(overlap)
            if score > highest_score:
                highest_score = score
                best_match = {"archetype_id": arc_id, **arc, "matched_triggers": list(overlap)}

        # Fallback to wait_what if no specific keyword matched
        if not best_match and words:
            return {"archetype_id": "wait_what", **cls.ARCHETYPES["wait_what"], "matched_triggers": []}

        return best_match


class MemePlateGenerator:
    """Renders 1080x1920 vertical meme plates and transparent reaction badges."""

    WIDTH = 1080
    HEIGHT = 1920

    # Mobile safe zones
    SAFE_TOP = 220
    SAFE_BOTTOM = 1560
    SAFE_LEFT = 100
    SAFE_RIGHT = 920

    @classmethod
    def _get_font(cls, size: int) -> ImageFont.ImageFont:
        for font_name in ["arialbd.ttf", "arial.ttf", "segoeui.ttf", "DejaVuSans-Bold.ttf"]:
            try:
                return ImageFont.truetype(font_name, size)
            except Exception:
                continue
        return ImageFont.load_default()

    @classmethod
    def create_meme_card(
        cls,
        caption_text: str,
        output_path: str,
        media_image_path: Optional[str] = None,
        archetype_id: str = "wait_what",
        card_theme: str = "dark"
    ) -> str:
        """
        Renders a viral 9:16 vertical meme card adhering to mobile safe zones.
        """
        out_file = Path(output_path).resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)

        arc = MemeArchetypeCatalog.ARCHETYPES.get(archetype_id, MemeArchetypeCatalog.ARCHETYPES["wait_what"])
        accent = arc.get("accent_color", (239, 68, 68))

        # Base 9:16 canvas
        bg_color = (15, 15, 20, 255) if card_theme == "dark" else (245, 245, 250, 255)
        img = Image.new("RGBA", (cls.WIDTH, cls.HEIGHT), bg_color)
        draw = ImageDraw.Draw(img)

        # Container dimensions (Safe-zone compliant)
        card_x1 = cls.SAFE_LEFT
        card_x2 = cls.SAFE_RIGHT
        card_w = card_x2 - card_x1
        card_y1 = 400
        card_y2 = 1450

        # Draw container card with rounded corners
        card_bg = (28, 28, 36, 255) if card_theme == "dark" else (255, 255, 255, 255)
        draw.rounded_rectangle([card_x1, card_y1, card_x2, card_y2], radius=28, fill=card_bg, outline=accent, width=4)

        # Draw Accent Badge Header
        badge_text = arc["name"].upper()
        font_badge = cls._get_font(28)
        badge_w = int(draw.textlength(badge_text, font=font_badge)) + 40
        badge_x = card_x1 + (card_w - badge_w) // 2
        badge_y = card_y1 + 30
        draw.rounded_rectangle([badge_x, badge_y, badge_x + badge_w, badge_y + 44], radius=14, fill=accent)
        draw.text((badge_x + 20, badge_y + 6), badge_text, fill=(255, 255, 255), font=font_badge)

        # Draw Main Caption Text
        caption = caption_text or arc["default_caption"]
        font_caption = cls._get_font(46)
        text_color = (255, 255, 255) if card_theme == "dark" else (20, 20, 25)

        # Word wrap caption
        lines = []
        words = caption.split()
        cur_line = []
        for word in words:
            test_line = " ".join(cur_line + [word])
            if draw.textlength(test_line, font=font_caption) < (card_w - 60):
                cur_line.append(word)
            else:
                lines.append(" ".join(cur_line))
                cur_line = [word]
        if cur_line:
            lines.append(" ".join(cur_line))

        text_y = badge_y + 70
        for line in lines[:3]:
            line_w = int(draw.textlength(line, font=font_caption))
            draw.text((card_x1 + (card_w - line_w) // 2, text_y), line, fill=text_color, font=font_caption)
            text_y += 56

        # Draw media box (or placeholder if no image provided)
        media_box_y1 = text_y + 25
        media_box_y2 = card_y2 - 35
        media_box_w = card_w - 60
        media_box_h = media_box_y2 - media_box_y1

        if media_image_path and Path(media_image_path).exists():
            try:
                media_img = Image.open(media_image_path).convert("RGBA")
                media_img.thumbnail((media_box_w, media_box_h), Image.Resampling.LANCZOS)
                paste_x = card_x1 + 30 + (media_box_w - media_img.width) // 2
                paste_y = media_box_y1 + (media_box_h - media_img.height) // 2
                img.paste(media_img, (paste_x, paste_y), media_img if media_img.mode == "RGBA" else None)
            except Exception:
                pass
        else:
            # Stylized reaction box
            draw.rounded_rectangle(
                [card_x1 + 30, media_box_y1, card_x1 + 30 + media_box_w, media_box_y2],
                radius=18,
                fill=(40, 40, 52, 255) if card_theme == "dark" else (240, 240, 245, 255),
                outline=(70, 70, 85, 255),
                width=2
            )
            center_x = card_x1 + 30 + media_box_w // 2
            center_y = media_box_y1 + media_box_h // 2
            emoji_font = cls._get_font(84)
            draw.text((center_x - 42, center_y - 50), "🔥", fill=(255, 255, 255), font=emoji_font)

        img.save(str(out_file), "PNG")
        return str(out_file)

    @classmethod
    def create_reaction_sticker(
        cls,
        text: str,
        output_path: str,
        archetype_id: str = "wait_what",
        width: int = 500,
        height: int = 240
    ) -> str:
        """
        Renders a compact, transparent PNG reaction sticker for corner overlay in reels.
        """
        out_file = Path(output_path).resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)

        arc = MemeArchetypeCatalog.ARCHETYPES.get(archetype_id, MemeArchetypeCatalog.ARCHETYPES["wait_what"])
        accent = arc.get("accent_color", (239, 68, 68))

        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Rounded pill with translucent dark glass background
        draw.rounded_rectangle([4, 4, width - 4, height - 4], radius=24, fill=(18, 18, 24, 230), outline=accent, width=4)

        font_title = cls._get_font(26)
        font_sub = cls._get_font(34)

        # Badge tag
        draw.text((24, 20), f"⚡ {arc['name'].upper()}", fill=accent, font=font_title)

        # Highlight message
        msg = text or arc["default_caption"]
        draw.text((24, 75), msg[:26], fill=(255, 255, 255), font=font_sub)

        img.save(str(out_file), "PNG")
        return str(out_file)


class VideoMemeInjector:
    """
    Slices reaction meme clips and stickers into video files using direct FFmpeg operations.
    """

    @staticmethod
    def is_ffmpeg_available() -> bool:
        return shutil.which("ffmpeg") is not None

    @classmethod
    def inject_cutaway_clip(
        cls,
        source_video_path: str,
        meme_clip_path: str,
        cut_timestamp_sec: float,
        output_video_path: str,
        meme_duration_sec: float = 1.2
    ) -> Dict[str, Any]:
        """
        Surgically slices a meme cutaway clip into the main video at cut_timestamp_sec.
        Workflow: [0 to T] of main -> [0 to D] of meme -> [T to END] of main.
        """
        src = Path(source_video_path).resolve()
        meme = Path(meme_clip_path).resolve()
        out = Path(output_video_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        if not cls.is_ffmpeg_available():
            return {"status": "ERROR", "error": "FFmpeg binary not found on PATH."}

        # Filter complex: Part A of main, scaled meme, Part B of main -> concatenated
        filter_complex = (
            f"[0:v]trim=0:{cut_timestamp_sec},setpts=PTS-STARTPTS[v0];"
            f"[0:a]atrim=0:{cut_timestamp_sec},asetpts=PTS-STARTPTS[a0];"
            f"[1:v]trim=0:{meme_duration_sec},scale=1080:1920:force_original_aspect_ratio=decrease,"
            f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setpts=PTS-STARTPTS[v1];"
            f"[1:a]atrim=0:{meme_duration_sec},asetpts=PTS-STARTPTS[a1];"
            f"[0:v]trim=start={cut_timestamp_sec},setpts=PTS-STARTPTS[v2];"
            f"[0:a]atrim=start={cut_timestamp_sec},asetpts=PTS-STARTPTS[a2];"
            f"[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]"
        )

        cmd = [
            "ffmpeg", "-y",
            "-i", str(src),
            "-i", str(meme),
            "-filter_complex", filter_complex,
            "-map", "[v]",
            "-map", "[a]",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "22",
            "-c:a", "aac",
            "-b:a", "192k",
            str(out)
        ]

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
            if res.returncode == 0 and out.exists():
                return {
                    "status": "SUCCESS",
                    "output_path": str(out),
                    "cut_time": cut_timestamp_sec,
                    "duration": meme_duration_sec
                }
            return {"status": "ERROR", "error": res.stderr[:500]}
        except Exception as e:
            return {"status": "ERROR", "error": str(e)}

    @classmethod
    def overlay_meme_sticker(
        cls,
        source_video_path: str,
        sticker_png_path: str,
        start_time_sec: float,
        duration_sec: float,
        output_video_path: str,
        x_pos: int = 120,
        y_pos: int = 400
    ) -> Dict[str, Any]:
        """
        Overlays a transparent meme sticker/badge onto the video in the safe zone.
        """
        src = Path(source_video_path).resolve()
        sticker = Path(sticker_png_path).resolve()
        out = Path(output_video_path).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        if not cls.is_ffmpeg_available():
            return {"status": "ERROR", "error": "FFmpeg binary not found on PATH."}

        end_time_sec = start_time_sec + duration_sec
        filter_str = f"[0:v][1:v]overlay={x_pos}:{y_pos}:enable='between(t,{start_time_sec},{end_time_sec})'[v]"

        cmd = [
            "ffmpeg", "-y",
            "-i", str(src),
            "-i", str(sticker),
            "-filter_complex", filter_str,
            "-map", "[v]",
            "-map", "0:a?",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "22",
            "-c:a", "copy",
            str(out)
        ]

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
            if res.returncode == 0 and out.exists():
                return {
                    "status": "SUCCESS",
                    "output_path": str(out),
                    "start_time": start_time_sec,
                    "duration": duration_sec
                }
            return {"status": "ERROR", "error": res.stderr[:500]}
        except Exception as e:
            return {"status": "ERROR", "error": str(e)}

    @classmethod
    def auto_plan_memes_from_transcript(
        cls,
        word_segments: List[Dict[str, Any]],
        max_memes: int = 2,
        min_spacing_sec: float = 8.0
    ) -> List[Dict[str, Any]]:
        """
        Analyzes timestamped transcript segments and proposes optimal meme cutaways.
        """
        planned = []
        last_time = -min_spacing_sec

        for seg in word_segments:
            text = seg.get("word") or seg.get("text") or ""
            start = float(seg.get("start", 0.0))

            if (start - last_time) >= min_spacing_sec:
                match = MemeArchetypeCatalog.match_transcript_text(text)
                if match and match.get("matched_triggers"):
                    planned.append({
                        "timestamp_sec": round(start, 2),
                        "trigger_word": text,
                        "archetype": match["archetype_id"],
                        "name": match["name"],
                        "sfx": match["recommended_sfx"],
                        "caption": match["default_caption"],
                        "duration": match["duration"]
                    })
                    last_time = start
                    if len(planned) >= max_memes:
                        break

        return planned
