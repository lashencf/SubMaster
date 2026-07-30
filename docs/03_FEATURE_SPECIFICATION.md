# Feature Specification

## Feature 1: Select Video File

### Description

User can select a single local video file from macOS Finder.

### Requirements

- Show a file picker.
- Allow only supported file formats.
- Display selected file name in the UI.
- Validate that the file exists.
- Validate that the file contains audio.

### Supported Extensions

- .mp4
- .mkv
- .mov
- .avi
- .webm
- .m4v

### Acceptance Criteria

- User can select a valid video file.
- Invalid file types are rejected with a clear message.
- Selected file path is displayed in the app.

---

## Feature 2: Drag and Drop Video

### Description

User can drag and drop a video file into the app window.

### Requirements

- App window should include a drag-and-drop area.
- Dropped files must be validated.
- Multiple dropped files can be supported later, but Version 1 may support only one file.

### Acceptance Criteria

- User can drag a .mp4 or .mkv file into the app.
- App displays the selected file.
- Invalid files show a friendly error.

---

## Feature 3: Model Selection

### Description

User can choose transcription model quality.

### Options

- Fast
- Balanced
- Accurate

### Internal mapping

Fast:

- small

Balanced:

- medium

Accurate:

- large-v3 or large-v3-turbo

### Acceptance Criteria

- User can choose model before processing.
- App remembers last selected model if possible.
- Default should be Balanced.

---

## Feature 4: Language Selection

### Description

User can select audio language or allow automatic detection.

### Options

- Auto Detect
- English
- Sinhala
- Tamil
- Hindi
- Other supported languages

### Acceptance Criteria

- Auto Detect is default.
- If user selects a language, pass it to the transcription engine.
- If auto detect is selected, allow Whisper to detect language.
- as for subtitle output language there should be a drop down menu to choose a langaue if user wish to change the default langauge(english).

---

## Feature 5: Generate SRT

### Description

The app generates a valid .srt subtitle file from the selected video.

### Requirements

- Each subtitle block must contain:
- Sequential number
- Start timestamp
- End timestamp
- Subtitle text
- Timestamp format must be:
- 00:00:01,000 --&gt; 00:00:04,000
- Empty segments must be ignored.
- Long lines should be split for readability.

### Acceptance Criteria

- Generated .srt file opens in VLC, IINA, or other media players.
- Subtitle timing matches speech reasonably well.
- File is saved next to source video by default.

---

## Feature 6: Progress Display

### Description

The app shows progress during processing.

### Requirements

Show status messages such as:

- Preparing file
- Extracting audio
- Loading model
- Transcribing
- Creating subtitle file
- Completed

### Acceptance Criteria

- UI does not freeze during processing.
- User can see what stage is running.
- Completion message shows output file location.

---

## Feature 7: Error Handling

### Description

The app must show friendly error messages instead of crashing.

### Required Errors

- Unsupported video file.
- No audio track found.
- Cannot read file.
- Cannot write output file.
- Model failed to load.
- Transcription failed.
- Not enough disk space.

### Acceptance Criteria

- App never crashes for common errors.
- User sees clear explanation and possible fix.