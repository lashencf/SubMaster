# UI and UX Requirements

## Design Goal

The app should be simple, clean, and easy to use for non-technical users.

The user should be able to generate subtitles in three steps:

1. Select video.
2. Choose quality.
3. Click Generate.

## Main Window Layout

The main app window should include:

1. App title
2. Drag-and-drop file area
3. Browse button
4. Selected file display
5. Model quality dropdown
6. Language dropdown
7. Output location option
8. Generate SRT button
9. Progress bar
10. Status message area
11. Open output folder button after completion

## Suggested UI Text

Title:

Local Subtitle Generator

Subtitle:

Generate synced .srt subtitle files from videos locally on your Mac.

Drag area:

Drop video file here or click Browse

Generate button:

Generate SRT

Progress messages:

- Preparing video...
- Extracting audio...
- Loading transcription model...
- Transcribing speech...
- Creating subtitle file...
- Completed successfully.

Error example:

No audio track was found in this video. Please select another file.

## User Flow

### Normal Flow

1. User opens the app.
2. User drags video into the app.
3. App validates the file.
4. User selects quality.
5. User clicks Generate SRT.
6. App shows progress.
7. App saves .srt file.
8. App shows success message.
9. User can open output folder.

### Error Flow

1. User selects unsupported file.
2. App rejects file.
3. App shows clear error.
4. User selects another file.

## UI Rules

- Disable Generate button until a valid file is selected.
- Disable inputs while processing.
- Show Cancel button during processing.
- Show clear success/failure result.
- Avoid technical error dumps in the main UI.
- Keep detailed logs in a separate log file for debugging.

## Accessibility

- Buttons should have clear text.
- Progress should not depend on color only.
- Status messages should be readable.
- App should support macOS light and dark mode if possible.