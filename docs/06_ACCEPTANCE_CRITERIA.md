```markdown
# Acceptance Criteria

## General Acceptance Criteria

The app is accepted when it can generate valid `.srt` subtitle files from local video files on macOS without using cloud services.

---

## File Input

### Criteria

- App accepts `.mp4`.
- App accepts `.mkv`.
- App accepts `.mov`.
- App rejects unsupported files.
- App shows selected file name.
- App handles paths with spaces.

### Test Cases

1. Select `sample.mp4`.
2. Select `sample video with spaces.mp4`.
3. Select `sample.mkv`.
4. Select unsupported file `document.pdf`.

Expected result:

- Valid videos are accepted.
- Unsupported files show an error.

---

## Audio Extraction

### Criteria

- App extracts audio from video.
- App detects if no audio stream exists.
- App does not crash on corrupted files.

### Test Cases

1. Video with normal audio.
2. Video without audio.
3. Corrupted video file.

Expected result:

- Normal file processes successfully.
- No-audio file shows clear error.
- Corrupted file shows clear error.

---

## Transcription

### Criteria

- App transcribes speech locally.
- App returns timestamped segments.
- App supports at least one Whisper model.
- App does not require internet during transcription.

### Test Cases

1. Short 30-second video.
2. 5-minute video.
3. Video with background noise.

Expected result:

- App generates subtitle text.
- Timestamps are present.
- User receives completion message.

---

## SRT Output

### Criteria

- SRT file is generated.
- SRT format is valid.
- Subtitle indexes are sequential.
- Timestamp format is correct.
- Output file is saved next to source video.

### Valid SRT Example

```srt
1
00:00:01,000 --> 00:00:03,500
Hello, welcome to this video.

2
00:00:04,000 --> 00:00:06,200
Today we are testing subtitle generation.
Test Cases
Open generated SRT in VLC.
Open generated SRT in IINA.
Rename SRT same as video and check auto subtitle load.
Expected result:
Media player loads subtitles correctly.
Subtitles are roughly synced with speech.
UI Behavior
Criteria
Generate button is disabled until valid file is selected.
UI does not freeze during processing.
Progress/status is visible.
Success message shows output path.
Error message is user-friendly.
Privacy
Criteria
No cloud API is used.
No file is uploaded.
App works offline after model availability.
User data remains local.
Packaging
Criteria
For final build:
App launches from Finder.
User does not need Terminal.
App icon appears correctly.
Required dependencies are bundled.
App can be moved to Applications folder.