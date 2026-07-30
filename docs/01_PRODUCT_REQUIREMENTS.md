# Product Requirements Document

## App Name

SubMaster

## Objective

Build a fully local macOS application that allows users to select video files such as .mp4, .mkv, .mov, and .avi, automatically transcribe the spoken audio, and generate a correctly timed .srt subtitle file.

The app must work offline and should not upload video or audio files to any cloud service.

## Primary User Goal

The user wants to generate subtitle files from local video files with accurate speech-to-text transcription and synchronized timestamps.

## Core Requirements

1. The app must allow the user to select one or more video files.
2. The app must support common video formats:
- .mp4
- .mkv
- .mov
- .avi
- .webm
3. The app must extract audio from the video file.
4. The app must transcribe speech locally using a Whisper-based engine.
5. The app must generate an .srt file with accurate timestamps.
6. The generated .srt file must be saved next to the original video by default.
7. The app must show progress during processing.
8. The app must show success and error messages clearly.
9. The app must work without internet after installation/model download.
10. The app must not require the user to use Terminal.

## Non-Goals for Version 1

The following are not required in the first version:

1. Subtitle editing UI.
2. Translation.
3. Speaker diarization.
4. Hardcoding subtitles into video.
5. Cloud transcription.
6. Mobile app support.
7. Windows support.

## Target Platform

macOS on Apple Silicon.

Minimum target:

- macOS 14 or later preferred.
- Apple Silicon Mac recommended.

## Recommended MVP Stack

For the MVP, build with:

- Python 3.11+
- faster-whisper
- PySide6 for UI
- PyAV or FFmpeg for media decoding
- srt Python package for subtitle generation

## Future Native Stack

For a future production macOS version:

- Swift
- SwiftUI
- WhisperKit
- AVFoundation or FFmpeg
- Core ML Whisper models

## Success Criteria

The project is successful when:

1. User can open the app.
2. User can select a video file.
3. App processes the video locally.
4. App creates a valid .srt file.
5. Created srt file alway should be in english by default.
6. In UI it should allow user to select a langauge for SRT file if they prefer not to use English(english by default).
7. The .srt timing is reasonably synchronized with speech.
8. App displays progress and completion status.
9. App handles errors gracefully.