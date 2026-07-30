"""SRT file generator service."""

from pathlib import Path
from typing import List, Optional
import srt
from app.data_models.job_state import TranscriptionSegment
from app.utils.time_format import seconds_to_timedelta
from app.utils.logger import logger

MAX_CHARS_PER_LINE = 42
MAX_LINES_PER_SUBTITLE = 2


class SRTWriterError(Exception):
    """Exception raised when writing SRT file fails."""
    pass


class SRTWriter:
    """Formats transcription segments into valid SRT subtitles and writes to file."""

    @staticmethod
    def generate_srt_path(video_path: Path, output_dir: Optional[Path] = None, overwrite: bool = False) -> Path:
        """
        Generate target .srt file path beside video or in specified output directory.
        If file exists and overwrite is False, auto-creates video_1.srt, video_2.srt, etc.
        """
        target_dir = output_dir if output_dir else video_path.parent
        target_dir.mkdir(parents=True, exist_ok=True)

        base_name = video_path.stem
        candidate = target_dir / f"{base_name}.srt"

        if not candidate.exists() or overwrite:
            return candidate

        counter = 1
        while True:
            candidate = target_dir / f"{base_name}_{counter}.srt"
            if not candidate.exists():
                return candidate
            counter += 1

    @staticmethod
    def split_text_lines(text: str, max_chars: int = MAX_CHARS_PER_LINE) -> str:
        """
        Split a long subtitle text block into balanced readable lines.
        """
        text = " ".join(text.split())  # Normalize whitespaces
        if len(text) <= max_chars:
            return text

        words = text.split(" ")
        lines = []
        current_line = []

        for word in words:
            candidate = " ".join(current_line + [word])
            if len(candidate) <= max_chars:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                current_line = [word]

        if current_line:
            lines.append(" ".join(current_line))

        return "\n".join(lines[:MAX_LINES_PER_SUBTITLE])

    @staticmethod
    def write_srt(
        segments: List[TranscriptionSegment],
        video_path: Path,
        output_dir: Optional[Path] = None,
        overwrite: bool = False,
    ) -> Path:
        """
        Convert transcription segments into SRT format and write to file.

        Args:
            segments: List of TranscriptionSegment objects.
            video_path: Path of source video.
            output_dir: Custom output directory (optional).
            overwrite: Whether to overwrite existing .srt file.

        Returns:
            Path of created .srt file.
        """
        srt_filepath = SRTWriter.generate_srt_path(video_path, output_dir, overwrite)
        logger.info(f"Writing SRT file to '{srt_filepath}' ({len(segments)} segments)")

        subtitle_blocks = []
        index = 1

        for seg in segments:
            clean_text = SRTWriter.split_text_lines(seg.text)
            if not clean_text:
                continue

            sub = srt.Subtitle(
                index=index,
                start=seconds_to_timedelta(seg.start),
                end=seconds_to_timedelta(seg.end),
                content=clean_text,
            )
            subtitle_blocks.append(sub)
            index += 1

        try:
            srt_content = srt.compose(subtitle_blocks)
            # Ensure file ends with trailing newline
            if not srt_content.endswith("\n"):
                srt_content += "\n"

            with open(srt_filepath, "w", encoding="utf-8") as f:
                f.write(srt_content)

            logger.info(f"Successfully generated SRT file: '{srt_filepath}'")
            return srt_filepath
        except Exception as e:
            logger.error(f"Failed to write SRT file to '{srt_filepath}': {e}")
            raise SRTWriterError(f"Failed to generate subtitle file: {str(e)}")
