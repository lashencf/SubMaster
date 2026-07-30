"""Job manager service coordinating video validation, audio extraction, transcription, and SRT creation."""

from pathlib import Path
from typing import Callable, Optional
from app.data_models.job_state import JobOptions, JobStatus, ProcessingJob
from app.services.audio_extractor import AudioExtractor
from app.services.file_validator import FileValidator
from app.services.srt_writer import SRTWriter
from app.services.transcriber import Transcriber
from app.services.translator import ArgosTranslatorService
from app.utils.logger import logger


class JobManager:
    """Manages subtitle generation jobs and state transitions."""

    def __init__(self):
        self.current_job: Optional[ProcessingJob] = None
        self._cancelled: bool = False

    def cancel_current_job(self):
        """Cancel the running job."""
        self._cancelled = True
        if self.current_job:
            self.current_job.status = JobStatus.CANCELLED
            self.current_job.status_message = "Job cancelled by user."
            logger.info(f"Cancellation requested for job {self.current_job.job_id}")

    def is_cancelled(self) -> bool:
        """Return True if job cancellation was requested."""
        return self._cancelled

    def process_video(
        self,
        video_path: str | Path,
        options: Optional[JobOptions] = None,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> ProcessingJob:
        """
        Execute full processing pipeline for a video file.

        Args:
            video_path: Path to target video file.
            options: Configuration options (model name, language, output_dir, overwrite).
            progress_callback: Callback receiving (progress_percent, status_message).

        Returns:
            ProcessingJob dataclass instance containing final job state and generated srt_path.
        """
        self._cancelled = False
        video_file = Path(video_path).resolve()
        options = options or JobOptions()

        job = ProcessingJob(video_path=video_file, options=options)
        self.current_job = job

        def update_progress(pct: float, msg: str):
            job.progress_percent = pct
            job.status_message = msg
            logger.info(f"[{job.status.value}] {pct:.1f}% - {msg}")
            if progress_callback:
                progress_callback(pct, msg)

        try:
            # 1. Step 1: Validate input video
            job.status = JobStatus.PENDING
            update_progress(5.0, f"Validating video file '{video_file.name}'...")
            
            is_valid, err_msg = FileValidator.validate_file(video_file)
            if not is_valid:
                raise ValueError(err_msg)

            if self.is_cancelled():
                job.status = JobStatus.CANCELLED
                return job

            # 2. Step 2: Extract audio track
            job.status = JobStatus.EXTRACTING_AUDIO
            wav_path = AudioExtractor.extract_audio(
                video_file, job.job_id, progress_callback=update_progress
            )

            try:
                if self.is_cancelled():
                    job.status = JobStatus.CANCELLED
                    return job

                # 3. Step 3 & 4: Load model and transcribe audio
                job.status = JobStatus.TRANSCRIBING
                transcriber = Transcriber(model_name=options.model_name)

                # Determine Whisper task and if Argos is needed
                output_lang = options.output_language.strip().lower()
                input_lang = options.language.strip().lower() if options.language else None

                if output_lang == "english":
                    whisper_task = "translate"
                    needs_argos = False
                elif input_lang and output_lang == input_lang:
                    whisper_task = "transcribe"
                    needs_argos = False
                else:
                    whisper_task = "translate"  # Get English base for Argos
                    needs_argos = True

                if whisper_task == "translate":
                    update_progress(45.0, "Translating speech to English (Whisper)...")
                else:
                    update_progress(45.0, f"Transcribing speech ({options.output_language.title()})...")

                segments, detected_lang = transcriber.transcribe(
                    audio_path=wav_path,
                    language=options.language,
                    task=whisper_task,
                    progress_callback=update_progress,
                    is_cancelled=self.is_cancelled,
                )

                if self.is_cancelled():
                    job.status = JobStatus.CANCELLED
                    return job

                # 4. Step 5: Translate with Argos if needed
                if needs_argos:
                    # If auto-detect found the audio is already the target language, 
                    # Whisper still translated it to English (since task="translate"). 
                    # We translate it back to the target language via Argos.
                    to_code = ArgosTranslatorService.resolve_language_code(output_lang)
                    if to_code and to_code != "en":
                        update_progress(85.0, f"Preparing translation package for {output_lang.title()}...")
                        ArgosTranslatorService.install_package_if_needed(to_code, progress_callback=update_progress)
                        
                        if self.is_cancelled():
                            job.status = JobStatus.CANCELLED
                            return job
                            
                        update_progress(90.0, f"Translating subtitles to {output_lang.title()}...")
                        segments = ArgosTranslatorService.translate_segments(
                            segments=segments,
                            output_language=output_lang,
                            progress_callback=update_progress
                        )

                if self.is_cancelled():
                    job.status = JobStatus.CANCELLED
                    return job

                # 5. Step 6: Format and write SRT file
                job.status = JobStatus.GENERATING_SUBTITLES
                update_progress(92.0, "Creating subtitle file...")

                srt_file = SRTWriter.write_srt(
                    segments=segments,
                    video_path=video_file,
                    output_dir=options.output_dir,
                    overwrite=options.overwrite,
                )

                job.srt_path = srt_file
                job.status = JobStatus.COMPLETED
                update_progress(
                    100.0, f"Successfully created subtitles: '{srt_file.name}'"
                )
                return job

            finally:
                # Always cleanup temporary WAV audio file
                AudioExtractor.cleanup_temp_audio(job.job_id)

        except Exception as e:
            if self.is_cancelled():
                job.status = JobStatus.CANCELLED
                job.status_message = "Job cancelled."
            else:
                job.status = JobStatus.FAILED
                job.error_message = str(e)
                job.status_message = f"Error: {str(e)}"
                logger.error(f"Job failed for '{video_file.name}': {e}")
            return job
