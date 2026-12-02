"""
OneTake Smart Jump-Cutter & Punch-In Engine for ContentAI.
Surgically cuts dead pauses (>0.28s) and injects alternating camera punch-ins
(1.0x wide <-> 1.20x close-up) on speech boundaries to maximize social viewer retention.
Supports Faster-Whisper with automatic fallback to FFmpeg silencedetect.
"""
import os
import re
import shutil
import subprocess
import logging
from pathlib import Path
from typing import List, Tuple, Optional

logger = logging.getLogger(__name__)


class OneTakeCutter:
    """Removes dead air and injects dynamic punch-ins on speech segments."""

    def __init__(self, whisper_model: str = "base"):
        self.whisper_model_name = whisper_model
        self._whisper_model = None

    def _get_speech_ranges_whisper(self, input_video: str, silence_thresh_sec: float) -> Optional[List[Tuple[float, float]]]:
        """Attempts transcription with Faster-Whisper if available."""
        try:
            from faster_whisper import WhisperModel
            if self._whisper_model is None:
                self._whisper_model = WhisperModel(self.whisper_model_name, device="cpu", compute_type="int8")
            segments, _ = self._whisper_model.transcribe(input_video, word_timestamps=True)
            speech_ranges: List[Tuple[float, float]] = []
            for s in segments:
                if s.end - s.start > 0.2:
                    speech_ranges.append((round(s.start, 3), round(s.end, 3)))
            return speech_ranges if speech_ranges else None
        except Exception as e:
            logger.debug(f"Whisper transcription unavailable: {e}. Falling back to FFmpeg silencedetect.")
            return None

    def _get_speech_ranges_ffmpeg(self, input_video: str, silence_thresh_sec: float = 0.28, noise_db: float = -30.0) -> List[Tuple[float, float]]:
        """Detects speech intervals by inverting FFmpeg silencedetect intervals."""
        ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
        cmd = [
            ffmpeg_bin, "-i", input_video,
            "-af", f"silencedetect=noise={noise_db}dB:d={silence_thresh_sec}",
            "-f", "null", "-"
        ]
        res = subprocess.run(cmd, stderr=subprocess.PIPE, text=True, errors="replace")
        output = res.stderr

        silence_starts = [float(m.group(1)) for m in re.finditer(r"silence_start:\s*([\d\.]+)", output)]
        silence_ends = [float(m.group(1)) for m in re.finditer(r"silence_end:\s*([\d\.]+)", output)]

        # Determine total duration
        dur_match = re.search(r"Duration:\s*(\d+):(\d+):([\d\.]+)", output)
        total_duration = 10.0
        if dur_match:
            hours, mins, secs = dur_match.groups()
            total_duration = int(hours) * 3600 + int(mins) * 60 + float(secs)

        if not silence_starts:
            return [(0.0, round(total_duration, 3))]

        speech_ranges: List[Tuple[float, float]] = []
        current_pos = 0.0

        for i, s_start in enumerate(silence_starts):
            if s_start > current_pos + 0.12:
                speech_ranges.append((round(current_pos, 3), round(s_start, 3)))
            if i < len(silence_ends):
                current_pos = silence_ends[i]

        if current_pos < total_duration - 0.12:
            speech_ranges.append((round(current_pos, 3), round(total_duration, 3)))

        return speech_ranges or [(0.0, round(total_duration, 3))]

    def detect_speech_ranges(self, input_video: str, silence_thresh_sec: float = 0.28) -> List[Tuple[float, float]]:
        """Identifies active speech intervals via Whisper or FFmpeg."""
        ranges = self._get_speech_ranges_whisper(input_video, silence_thresh_sec)
        if ranges is None:
            ranges = self._get_speech_ranges_ffmpeg(input_video, silence_thresh_sec)
        return ranges

    def process_talking_head(
        self,
        input_video: str,
        output_video: str,
        silence_thresh_sec: float = 0.28,
        zoom_punch_scale: float = 1.20
    ) -> str:
        """
        Removes silent pauses and applies alternating 1.0x / 1.20x camera punch-ins.
        Returns the path to the processed MP4.
        """
        in_path = Path(input_video).resolve()
        out_path = Path(output_video).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if not in_path.exists():
            raise FileNotFoundError(f"Source video does not exist: {in_path}")

        ranges = self.detect_speech_ranges(str(in_path), silence_thresh_sec=silence_thresh_sec)
        if not ranges:
            shutil.copy(str(in_path), str(out_path))
            return str(out_path)

        # Build FFmpeg filtergraph splicing segments with alternating zoom punch-in
        ffmpeg_bin = shutil.which("ffmpeg") or "ffmpeg"
        filter_parts = []
        v_inputs = []
        a_inputs = []

        for idx, (start_t, end_t) in enumerate(ranges):
            dur = max(0.1, end_t - start_t)
            # Alternating framing: even = 1.0x (normal), odd = punch-in (1.20x)
            is_punched = (idx % 2 == 1)
            v_tag = f"v{idx}"
            a_tag = f"a{idx}"

            if is_punched:
                # Digital punch-in zoom centered on upper-middle subject face
                zoom_filter = (
                    f"trim=start={start_t}:duration={dur},setpts=PTS-STARTPTS,"
                    f"scale=1080*1.2:1920*1.2,crop=1080:1920:(in_w-1080)/2:(in_h-1920)*0.35"
                )
            else:
                zoom_filter = f"trim=start={start_t}:duration={dur},setpts=PTS-STARTPTS,scale=1080:1920"

            filter_parts.append(f"[0:v]{zoom_filter}[{v_tag}];")
            filter_parts.append(f"[0:a]atrim=start={start_t}:duration={dur},asetpts=PTS-STARTPTS[{a_tag}];")
            v_inputs.append(f"[{v_tag}]")
            a_inputs.append(f"[{a_tag}]")

        concat_v = "".join(v_inputs)
        concat_a = "".join(a_inputs)
        n = len(ranges)
        full_filtergraph = "".join(filter_parts) + f"{concat_v}concat=n={n}:v=1:a=0[outv];{concat_a}concat=n={n}:v=0:a=1[outa]"

        cmd = [
            ffmpeg_bin, "-y",
            "-i", str(in_path),
            "-filter_complex", full_filtergraph,
            "-map", "[outv]",
            "-map", "[outa]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k",
            str(out_path)
        ]

        logger.info(f"Executing OneTake jump-cut & punch-in filter across {n} segments...")
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            logger.warning(f"OneTake filter failed ({res.stderr[:200]}). Falling back to direct trim.")
            shutil.copy(str(in_path), str(out_path))

        return str(out_path)
