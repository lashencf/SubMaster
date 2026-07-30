"""Data models and enums for processing jobs."""

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import uuid


class JobStatus(Enum):
    PENDING = "Pending"
    EXTRACTING_AUDIO = "Extracting Audio"
    TRANSCRIBING = "Transcribing Speech"
    GENERATING_SUBTITLES = "Creating Subtitles"
    COMPLETED = "Completed"
    FAILED = "Failed"
    CANCELLED = "Cancelled"


@dataclass
class TranscriptionSegment:
    """Represents a single timed segment of transcribed speech."""
    start: float
    end: float
    text: str


@dataclass
class JobOptions:
    """Configuration options for a subtitle generation job."""
    model_name: str = "medium"  # "small", "medium", "large-v3-turbo"
    language: str | None = None  # None for auto-detect, or e.g. "en", "si", "ta", "hi"
    output_language: str = "english"  # Subtitle output language (default: English via Whisper translate)
    output_dir: Path | None = None
    overwrite: bool = False


@dataclass
class ProcessingJob:
    """Holds job execution state and metadata."""
    video_path: Path
    options: JobOptions = field(default_factory=JobOptions)
    job_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: JobStatus = JobStatus.PENDING
    progress_percent: float = 0.0
    status_message: str = "Job initialized"
    srt_path: Path | None = None
    error_message: str | None = None
