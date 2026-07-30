"""Audio extraction service converting video audio tracks to 16kHz mono WAV."""

import os
import tempfile
import subprocess
from pathlib import Path
from typing import Callable, Optional
from app.utils.logger import logger


class AudioExtractionError(Exception):
    """Exception raised when audio extraction fails."""
    pass


class AudioExtractor:
    """Extracts audio from video files into 16kHz mono WAV format."""

    @staticmethod
    def extract_audio(
        video_path: Path,
        job_id: str,
        progress_callback: Optional[Callable[[float, str], None]] = None,
    ) -> Path:
        """
        Extract audio track from video file and save as 16kHz Mono WAV.

        Args:
            video_path: Input video file path.
            job_id: Unique job identifier for temporary folder naming.
            progress_callback: Optional callback receiving (progress_percent, status_msg).

        Returns:
            Path to extracted WAV audio file.
        """
        if progress_callback:
            progress_callback(10.0, "Extracting audio track...")

        # Create job-specific temp directory inside standard temp dir
        temp_dir = Path(tempfile.gettempdir()) / "local_subtitle_generator" / job_id
        temp_dir.mkdir(parents=True, exist_ok=True)
        output_wav_path = temp_dir / "audio.wav"

        logger.info(f"Extracting audio from '{video_path}' to '{output_wav_path}'")

        # Try PyAV extraction first, fallback to FFmpeg subprocess
        extracted = AudioExtractor._extract_with_pyav(video_path, output_wav_path)
        if not extracted:
            extracted = AudioExtractor._extract_with_ffmpeg(video_path, output_wav_path)

        if not extracted or not output_wav_path.exists() or output_wav_path.stat().st_size == 0:
            raise AudioExtractionError(
                f"Failed to extract audio from '{video_path}'. Ensure the file contains a valid audio stream."
            )

        if progress_callback:
            progress_callback(30.0, "Audio extracted successfully.")

        return output_wav_path

    @staticmethod
    def _extract_with_pyav(video_path: Path, output_wav_path: Path) -> bool:
        """Extract audio using PyAV."""
        try:
            import av

            input_container = av.open(str(video_path))
            audio_streams = [s for s in input_container.streams if s.type == "audio"]
            if not audio_streams:
                input_container.close()
                return False

            output_container = av.open(str(output_wav_path), mode="w", format="wav")
            out_stream = output_container.add_stream("pcm_s16le", rate=16000)
            out_stream.layout = "mono"

            resampler = av.AudioResampler(
                format="s16",
                layout="mono",
                rate=16000,
            )

            for packet in input_container.demux(audio_streams[0]):
                for frame in packet.decode():
                    resampled_frames = resampler.resample(frame)
                    if resampled_frames:
                        for resampled in resampled_frames:
                            for out_packet in out_stream.encode(resampled):
                                output_container.mux(out_packet)

            # Flush encoder
            for out_packet in out_stream.encode(None):
                output_container.mux(out_packet)

            output_container.close()
            input_container.close()
            return True
        except Exception as e:
            logger.warning(f"PyAV audio extraction failed: {e}. Trying FFmpeg fallback.")
            return False

    @staticmethod
    def _extract_with_ffmpeg(video_path: Path, output_wav_path: Path) -> bool:
        """Extract audio using FFmpeg subprocess CLI fallback."""
        try:
            cmd = [
                "ffmpeg",
                "-y",  # Overwrite
                "-i", str(video_path),
                "-vn",  # No video
                "-acodec", "pcm_s16le",
                "-ar", "16000",
                "-ac", "1",
                str(output_wav_path),
            ]
            result = subprocess.run(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            if result.returncode == 0 and output_wav_path.exists():
                return True
            logger.error(f"FFmpeg extraction failed with stderr: {result.stderr}")
            return False
        except Exception as e:
            logger.error(f"FFmpeg subprocess call failed: {e}")
            return False

    @staticmethod
    def cleanup_temp_audio(job_id: str):
        """Remove temporary audio files and directory for a job."""
        try:
            temp_dir = Path(tempfile.gettempdir()) / "local_subtitle_generator" / job_id
            if temp_dir.exists():
                for file in temp_dir.glob("*"):
                    file.unlink(missing_ok=True)
                temp_dir.rmdir()
                logger.info(f"Cleaned up temporary directory: '{temp_dir}'")
        except Exception as e:
            logger.warning(f"Failed to cleanup temp audio directory for job {job_id}: {e}")
