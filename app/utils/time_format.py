"""Utility functions for time and timestamp formatting in SRT standard."""

import datetime
from datetime import timedelta


def format_timestamp(seconds: float) -> str:
    """
    Format a time duration in seconds into SRT timestamp string: HH:MM:SS,mmm
    
    Example:
        123.456 -> "00:02:03,456"
    """
    if seconds < 0:
        seconds = 0.0
        
    total_millis = int(round(seconds * 1000))
    hours = total_millis // (3600 * 1000)
    total_millis %= (3600 * 1000)
    minutes = total_millis // (60 * 1000)
    total_millis %= (60 * 1000)
    secs = total_millis // 1000
    millis = total_millis % 1000
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def seconds_to_timedelta(seconds: float) -> timedelta:
    """Convert float seconds to datetime.timedelta for srt library usage."""
    if seconds < 0:
        seconds = 0.0
    return datetime.timedelta(seconds=seconds)
