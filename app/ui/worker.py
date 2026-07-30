"""QThread background worker for non-blocking UI processing."""

from pathlib import Path
from PySide6.QtCore import QThread, Signal
from app.data_models.job_state import JobOptions, ProcessingJob, JobStatus
from app.services.job_manager import JobManager
from app.utils.logger import logger


class ProcessingWorker(QThread):
    """Worker thread running transcription job pipeline off the main Qt UI thread."""

    progress_updated = Signal(float, str)  # (percent, status_message)
    job_finished = Signal(object)          # ProcessingJob instance
    job_failed = Signal(str)               # Error message string

    def __init__(self, video_path: str | Path, options: JobOptions, parent=None):
        super().__init__(parent)
        self.video_path = Path(video_path)
        self.options = options
        self.job_manager = JobManager()

    def run(self):
        """Execute processing pipeline in background thread."""
        logger.info(f"Worker thread started for '{self.video_path.name}'")

        def on_progress(pct: float, msg: str):
            self.progress_updated.emit(pct, msg)

        try:
            job = self.job_manager.process_video(
                video_path=self.video_path,
                options=self.options,
                progress_callback=on_progress,
            )

            if job.status == JobStatus.COMPLETED:
                self.job_finished.emit(job)
            elif job.status == JobStatus.CANCELLED:
                self.job_failed.emit("Job cancelled by user.")
            else:
                self.job_failed.emit(job.error_message or "Job failed unexpectedly.")

        except Exception as e:
            logger.error(f"Worker exception: {e}")
            self.job_failed.emit(str(e))

    def cancel(self):
        """Signal cancellation to job manager."""
        self.job_manager.cancel_current_job()
