"""CLI entrypoint for Local Subtitle Generator."""

import argparse
import sys
from pathlib import Path

from app.data_models.job_state import JobOptions, JobStatus
from app.services.job_manager import JobManager
from app.utils.logger import logger


def main():
    parser = argparse.ArgumentParser(
        description="Local Subtitle Generator CLI - Generate synced .srt subtitles from videos 100% locally."
    )
    parser.add_argument(
        "video_path",
        type=str,
        help="Path to input video file (.mp4, .mkv, .mov, .avi, .webm, .m4v)",
    )
    parser.add_argument(
        "-m",
        "--model",
        type=str,
        default="medium",
        choices=["tiny", "fast", "small", "balanced", "medium", "accurate", "large-v3-turbo"],
        help="Transcription model quality (default: balanced / medium)",
    )
    parser.add_argument(
        "-l",
        "--language",
        type=str,
        default="auto",
        help="Audio language code (e.g. 'en', 'si', 'ta', 'hi', or 'auto' for auto-detection)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Optional output directory path (default: same directory as video)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing .srt file if present",
    )
    parser.add_argument(
        "--output-language",
        type=str,
        default="english",
        help="Subtitle output language (default: 'english' via Whisper translate, others via transcribe)",
    )

    args = parser.parse_args()

    video_file = Path(args.video_path)

    output_dir = Path(args.output) if args.output else None
    options = JobOptions(
        model_name=args.model,
        language=args.language,
        output_language=args.output_language,
        output_dir=output_dir,
        overwrite=args.overwrite,
    )

    print("\n============================================")
    print("      LOCAL SUBTITLE GENERATOR (CLI)")
    print("============================================")
    print(f"Target Video : {video_file.name}")
    print(f"Model Quality: {args.model}")
    print(f"Language     : {args.language}")
    print(f"Output Lang  : {args.output_language}")
    print("--------------------------------------------\n")

    job_manager = JobManager()

    def on_progress(pct: float, msg: str):
        # Progress bar string
        bar_len = 30
        filled = int(round(bar_len * pct / 100.0))
        bar = "=" * filled + "-" * (bar_len - filled)
        sys.stdout.write(f"\r[{bar}] {pct:5.1f}% - {msg:<45}")
        sys.stdout.flush()

    job = job_manager.process_video(
        video_path=video_file,
        options=options,
        progress_callback=on_progress,
    )

    print("\n")
    if job.status == JobStatus.COMPLETED and job.srt_path:
        print(" SUCCESS!")
        print(f" Generated SRT file: {job.srt_path}")
        print("============================================\n")
        sys.exit(0)
    else:
        print(" FAILED!")
        print(f" Error: {job.error_message or job.status_message}")
        print("============================================\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
