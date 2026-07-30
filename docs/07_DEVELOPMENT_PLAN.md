```markdown
# Development Plan

## Project Strategy

Build the project in two phases.

Phase 1:

- Python MVP

Phase 2:

- Native macOS app using SwiftUI and WhisperKit

The MVP should prove that the transcription and SRT generation pipeline works correctly before investing time in a native macOS app.

---

## Phase 1: Python MVP

### Goal

Create a working local desktop app that can generate `.srt` files from video.

### Recommended Stack

- Python 3.11+
- PySide6
- faster-whisper
- PyAV or ffmpeg-python
- srt
- pathlib
- threading or multiprocessing

### MVP Features

1. Select video file.
2. Extract audio.
3. Transcribe using faster-whisper.
4. Generate `.srt`.
5. Show progress.
6. Save output next to original file.

### Folder Structure

```text
local-subtitle-generator/
├── app/
│   ├── main.py
│   ├── ui/
│   │   ├── main_window.py
│   │   └── widgets.py
│   ├── services/
│   │   ├── file_validator.py
│   │   ├── audio_extractor.py
│   │   ├── transcriber.py
│   │   ├── srt_writer.py
│   │   └── job_manager.py
│   ├── models/
│   │   └── job_state.py
│   └── utils/
│       ├── time_format.py
│       └── logger.py
├── tests/
│   ├── test_srt_writer.py
│   ├── test_time_format.py
│   └── test_file_validator.py
├── requirements.txt
├── README.md
└── run.py
Development Milestones
Milestone 1: CLI Proof of Concept
Build a command-line script:
Input:
video.mp4
Output:
video.srt
Acceptance:
Works on at least one .mp4.
Generates valid .srt.
Milestone 2: Basic UI
Build PySide6 UI with:
Browse button
Selected file label
Generate button
Status label
Acceptance:
User can select file from UI.
User can generate .srt.
Milestone 3: Progress and Error Handling
Add:
Progress bar
Background worker
Friendly errors
Cancel button
Acceptance:
UI does not freeze.
Errors are handled gracefully.
Milestone 4: Packaging
Package as macOS .app.
Possible packaging tools:
PyInstaller
Briefcase
Acceptance:
App opens by double-click.
No Terminal required.
Phase 2: Native macOS App
Goal
Rebuild the final app using native macOS technologies.
Recommended Stack
Swift
SwiftUI
WhisperKit
AVFoundation or bundled FFmpeg
Core ML models
Native App Features
Drag and drop video.
Model selection.
Language selection.
Background processing.
Progress reporting.
SRT file generation.
Sandboxed file access.
macOS app packaging.
Native Folder Structure
LocalSubtitleGenerator/
├── LocalSubtitleGeneratorApp.swift
├── Views/
│ ├── ContentView.swift
│ ├── DropZoneView.swift
│ ├── SettingsView.swift
│ └── ProgressView.swift
├── Services/
│ ├── VideoFileValidator.swift
│ ├── AudioExtractor.swift
│ ├── WhisperTranscriber.swift
│ ├── SRTWriter.swift
│ └── JobManager.swift
├── Models/
│ ├── TranscriptionSegment.swift
│ ├── SubtitleBlock.swift
│ └── ProcessingJob.swift
└── Utilities/
├── TimeFormatter.swift
└── Logger.swift
Native Acceptance Criteria
App runs as standalone .app.
App processes videos locally.
App generates valid .srt.
App is responsive during transcription.
App does not require Python.
App does not require Terminal.