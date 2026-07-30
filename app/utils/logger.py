"""Centralized logger setup for Local Subtitle Generator."""

import logging
import os
import sys
from pathlib import Path


def setup_logger(name: str = "subtitle_app", log_file: str | None = None) -> logging.Logger:
    """Configure and return a logger with console and optional file handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Log directory setup
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    else:
        # Default user log directory: ~/.local_subtitle_generator/logs/app.log
        default_log_dir = Path.home() / ".local_subtitle_generator" / "logs"
        default_log_dir.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(default_log_dir / "app.log", encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


logger = setup_logger()
