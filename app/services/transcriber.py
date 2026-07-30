"""Transcription service wrapping faster-whisper."""

import os
from pathlib import Path
from typing import Callable, List, Optional
from app.data_models.job_state import TranscriptionSegment
from app.utils.logger import logger

# Map user options to faster-whisper model sizes
MODEL_MAP = {
    "tiny": "tiny",
    "fast": "small",
    "balanced": "medium",
    "accurate": "large-v3-turbo",
    "small": "small",
    "medium": "medium",
    "large-v3-turbo": "large-v3-turbo",
    "large-v3": "large-v3",
}

# Estimated model sizes for progress reporting
MODEL_SIZES_EST = {
    "tiny": "~75 MB",
    "small": "~480 MB",
    "medium": "~1.5 GB",
    "large-v3-turbo": "~1.6 GB",
    "large-v3": "~3.1 GB",
}

# Language display name to ISO 639-1 code mapping
LANGUAGE_MAP = {
    "auto detect": None,
    "auto": None,
    "english": "en",
    "sinhala": "si",
    "tamil": "ta",
    "hindi": "hi",
    "spanish": "es",
    "french": "fr",
    "german": "de",
    "japanese": "ja",
    "chinese": "zh",
}


class TranscriberError(Exception):
    """Exception raised during speech transcription."""
    pass


class Transcriber:
    """Wrapper around faster-whisper for speech-to-text processing."""

    def __init__(self, model_name: str = "medium"):
        self.model_size = MODEL_MAP.get(model_name.lower(), "medium")
        self._model = None

    @staticmethod
    def is_model_cached(model_size: str) -> bool:
        """Check if model weights are already cached locally."""
        size = MODEL_MAP.get(model_size.lower(), "medium")
        base_dir = Path(__file__).parent.parent.parent / "ai_models" / "whisper"
        # faster-whisper downloads directly into download_root for the specific model
        # The structure is usually download_root / "models--Systran--faster-whisper-{size}"
        # Let's just check if there are files in the model folder.
        # Note: faster_whisper downloads to a folder based on huggingface repo name if download_root is used.
        cache_dir = base_dir / f"models--Systran--faster-whisper-{size}"
        if not cache_dir.exists():
            return False
        snapshots_dir = cache_dir / "snapshots"
        return snapshots_dir.exists() and any(snapshots_dir.iterdir())

    def _load_model(self, progress_callback: Optional[Callable[[float, str], None]] = None):
        """Lazy load the Whisper model into memory."""
        if self._model is not None:
            return

        cached = Transcriber.is_model_cached(self.model_size)
        est_size = MODEL_SIZES_EST.get(self.model_size, "")

        if cached:
            status_msg = f"Loading cached Whisper model '{self.model_size}'..."
        else:
            status_msg = f"Downloading model '{self.model_size}' ({est_size}) on first use... Please wait."

        if progress_callback:
            progress_callback(35.0, status_msg)

        logger.info(f"Loading faster-whisper model '{self.model_size}' (cached={cached})...")
        try:
            from faster_whisper import WhisperModel

            base_dir = Path(__file__).parent.parent.parent / "ai_models" / "whisper"
            base_dir.mkdir(parents=True, exist_ok=True)
            self._model = WhisperModel(
                self.model_size,
                device="cpu",
                compute_type="default",
                download_root=str(base_dir),
            )
            logger.info(f"Whisper model '{self.model_size}' loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load Whisper model '{self.model_size}': {e}")
            raise TranscriberError(
                f"Failed to load transcription model '{self.model_size}': {str(e)}"
            )

    def transcribe(
        self,
        audio_path: Path,
        language: Optional[str] = None,
        task: str = "transcribe",
        progress_callback: Optional[Callable[[float, str], None]] = None,
        is_cancelled: Optional[Callable[[], bool]] = None,
    ) -> tuple[List[TranscriptionSegment], Optional[str]]:
        """
        Transcribe WAV audio file into timed text segments.

        Args:
            audio_path: Path to WAV audio file.
            language: Optional language code or display name (e.g. 'en', 'Auto Detect').
            task: 'transcribe' for original-language output, 'translate' for English output.
                  Whisper's built-in translate task converts any speech to English.
            progress_callback: Callback(progress_percent, status_message).
            is_cancelled: Function returning True if job was cancelled.

        Returns:
            Tuple of (List[TranscriptionSegment], detected_language_code).
            detected_language_code is the ISO 639-1 code Whisper identified (e.g. 'en', 'ja').
        """
        self._load_model(progress_callback)

        # Normalize language option
        lang_code = None
        if language:
            lang_code = LANGUAGE_MAP.get(language.strip().lower(), language.strip().lower())
            if lang_code == "auto" or lang_code == "none":
                lang_code = None

        task_label = "Translating speech to English..." if task == "translate" else "Transcribing speech..."
        if progress_callback:
            progress_callback(50.0, task_label)

        logger.info(
            f"Starting transcription of '{audio_path}' with language='{lang_code or 'auto'}', task='{task}'"
        )

        try:
            segments_gen, info = self._model.transcribe(
                str(audio_path),
                language=lang_code,
                task=task,
                beam_size=5,
                word_timestamps=False,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500),
            )

            total_duration = info.duration if info and info.duration else 1.0
            detected_lang = info.language if info else "unknown"
            lang_prob = info.language_probability if info else 1.0

            logger.info(
                f"Audio duration: {total_duration:.2f}s, Detected language: {detected_lang} (prob: {lang_prob:.2f})"
            )

            segments: List[TranscriptionSegment] = []

            for seg in segments_gen:
                if is_cancelled and is_cancelled():
                    logger.info("Transcription cancelled by user.")
                    raise TranscriberError("Transcription was cancelled by user.")

                text = seg.text.strip()
                if not text:
                    continue

                segment_obj = TranscriptionSegment(
                    start=float(seg.start),
                    end=float(seg.end),
                    text=text,
                )
                segments.append(segment_obj)

                # Calculate progress percentage between 50% and 90%
                if progress_callback and total_duration > 0:
                    pct = 50.0 + min(40.0, (seg.end / total_duration) * 40.0)
                    progress_callback(
                        pct,
                        f"Transcribing... ({format_duration(seg.end)} / {format_duration(total_duration)})",
                    )

            if not segments:
                logger.warning("No speech segments were recognized in the audio track.")

            return segments, detected_lang

        except Exception as e:
            if "cancelled" in str(e).lower():
                raise
            logger.error(f"Error during transcription: {e}")
            raise TranscriberError(f"Transcription process failed: {str(e)}")


def format_duration(seconds: float) -> str:
    """Format seconds into M:SS."""
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins}:{secs:02d}"
