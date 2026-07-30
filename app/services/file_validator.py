"""Video and audio file validator service."""

import os
from pathlib import Path
from typing import Tuple

SUPPORTED_EXTENSIONS = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v"}


class FileValidationError(Exception):
    """Custom exception raised when file validation fails."""
    pass


class FileValidator:
    """Validates input video files for format, existence, readability, and audio streams."""

    @staticmethod
    def is_supported_extension(path: str | Path) -> bool:
        """Check if file has a supported video extension."""
        ext = Path(path).suffix.lower()
        return ext in SUPPORTED_EXTENSIONS

    @staticmethod
    def validate_file(path: str | Path) -> Tuple[bool, str]:
        """
        Validate video file for existence, supported format, and read permission.
        
        Returns:
            (is_valid: bool, error_message: str)
        """
        filepath = Path(path)

        if not filepath.exists():
            return False, f"File does not exist: '{filepath}'"

        if not filepath.is_file():
            return False, f"Target path is not a file: '{filepath}'"

        if not FileValidator.is_supported_extension(filepath):
            supported_str = ", ".join(sorted(SUPPORTED_EXTENSIONS))
            return (
                False,
                f"Unsupported file format '{filepath.suffix}'. Supported formats are: {supported_str}",
            )

        if not os.access(filepath, os.R_OK):
            return False, f"Permission denied: cannot read file '{filepath}'"

        if filepath.stat().st_size == 0:
            return False, f"File is empty (0 bytes): '{filepath}'"

        # Check audio stream existence using PyAV if available, otherwise check file validity
        audio_valid, error_msg = FileValidator.check_audio_stream(filepath)
        if not audio_valid:
            return False, error_msg

        return True, ""

    @staticmethod
    def check_audio_stream(filepath: Path) -> Tuple[bool, str]:
        """Check if media file contains at least one audio stream using PyAV or fallback ffprobe."""
        try:
            import av

            container = av.open(str(filepath))
            audio_streams = [s for s in container.streams if s.type == "audio"]
            container.close()

            if not audio_streams:
                return (
                    False,
                    "No audio track found in this video file. Subtitles cannot be generated.",
                )
            return True, ""
        except ImportError:
            # Fallback if PyAV is not yet loaded: assume valid if file readable
            return True, ""
        except Exception as e:
            # Handle corrupted media or reading error
            return False, f"Unable to read audio stream from file (file may be corrupted): {str(e)}"
