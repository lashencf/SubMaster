# Technical Architecture

## Overview

The application should be built as a local desktop app for macOS that converts video files into subtitle files.

The architecture should be modular so that the speech recognition engine can be changed later.

## High-Level Architecture

User Interface
↓
File Selection Manager
↓
Job Manager
↓
Audio Extraction Module
↓
Transcription Engine
↓
Subtitle Formatter
↓
SRT File Writer
↓
Result Notification

## Main Components

### 1. User Interface Layer

Responsible for:

- File selection.
- Drag-and-drop support.
- Progress display.
- Model selection.
- Language selection.
- Output folder selection.
- Start/cancel buttons.
- Error and success alerts.

Recommended MVP technology:

- PySide6

Future native technology:

- SwiftUI

### 2. File Selection Manager

Responsible for:

- Accepting supported video files.
- Validating file extensions.
- Checking file existence.
- Checking read permission.
- Passing valid files to the job manager.

Supported input formats:

- .mp4
- .mkv
- .mov
- .avi
- .webm
- .m4v

### 3. Job Manager

Responsible for:

- Managing one or multiple video processing jobs.
- Tracking job state.
- Preventing duplicate processing.
- Handling cancellation.
- Reporting progress to the UI.

Job states:

- Pending
- Extracting audio
- Transcribing
- Generating subtitles
- Completed
- Failed
- Cancelled

### 4. Audio Extraction Module

Responsible for:

- Extracting audio from video files.
- Converting to a Whisper-compatible format.
- Recommended internal format:
- WAV
- 16 kHz
- Mono
- PCM

The module should create temporary audio files and delete them after processing unless debug mode is enabled.

### 5. Transcription Engine

Responsible for:

- Loading the speech recognition model.
- Running transcription locally.
- Returning text segments with start and end timestamps.

For MVP:

- Use faster-whisper.

Recommended default model:

- medium for balanced speed and accuracy.

Advanced model options:

- small
- medium
- large-v3
- large-v3-turbo

### 6. Subtitle Formatter

Responsible for:

- Converting timestamped segments into SRT format.
- Formatting timestamps as:
- HH:MM:SS,mmm
- Splitting long subtitle text into readable lines.
- Ensuring subtitle indexes are sequential.
- Avoiding empty subtitle blocks.

### 7. SRT File Writer

Responsible for:

- Writing the final .srt file.
- Saving it beside the source video by default.

Example:

Input:

/Users/user/Movies/example.mp4

Output:

/Users/user/Movies/example.srt

If file exists, the app should either:

- Ask before overwriting, or
- Create a new file like example_1.srt.

### 8. Error Handler

Responsible for handling:

- Unsupported file format.
- Missing file permission.
- Corrupted media file.
- No audio stream found.
- Transcription failure.
- Insufficient disk space.
- Model loading failure.

## Data Flow

1. User selects video.
2. App validates file.
3. App extracts audio to temporary WAV.
4. App sends WAV file to Whisper engine.
5. Whisper returns timestamped segments.
6. App converts segments to SRT blocks.
7. App writes .srt file.
8. App deletes temporary audio file.
9. App displays success message.

## Privacy Requirements

The app must process everything locally.

The app must not:

- Upload video.
- Upload audio.
- Upload transcript.
- Use external API calls for transcription.
- Send telemetry without user permission.

## Performance Requirements

The app should:

- Process files without freezing the UI.
- Run transcription in a background thread or worker process.
- Display progress when possible.
- Support cancellation.
- Avoid loading the full video into memory unnecessarily.