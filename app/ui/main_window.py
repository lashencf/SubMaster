"""Main Window UI for Local Subtitle Generator using PySide6 with High Contrast & Output Location Selection."""

import os
from pathlib import Path
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QFont
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QProgressBar,
    QFileDialog,
    QMessageBox,
    QGroupBox,
    QRadioButton,
    QLineEdit,
    QButtonGroup,
)

from app.data_models.job_state import JobOptions, ProcessingJob
from app.services.file_validator import FileValidator
from app.services.srt_writer import SRTWriter
from app.services.transcriber import Transcriber
from app.ui.widgets import DragDropArea
from app.ui.worker import ProcessingWorker
from app.utils.logger import logger


class MainWindow(QMainWindow):
    """Main Application Window."""

    def __init__(self):
        super().__init__()

        self.selected_file_path: Path | None = None
        self.custom_output_dir: Path | None = None
        self.worker: ProcessingWorker | None = None
        self.last_generated_srt: Path | None = None

        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Local Subtitle Generator")
        self.resize(680, 750)
        self.setMinimumSize(600, 680)

        # Global Dark High-Contrast Theme
        self.setStyleSheet("""
            QMainWindow {
                background-color: #18181b;
            }
            QWidget {
                color: #f4f4f5;
                font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 13px;
                color: #f4f4f5;
                border: 1px solid #3f3f46;
                border-radius: 10px;
                margin-top: 10px;
                padding: 16px 12px 12px 12px;
                background-color: #27272a;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
                background-color: #27272a;
                color: #60a5fa;
            }
            QComboBox {
                border: 1px solid #52525b;
                border-radius: 6px;
                padding: 8px 10px;
                background-color: #3f3f46;
                color: #ffffff;
                font-size: 13px;
            }
            QComboBox:hover {
                border-color: #3b82f6;
            }
            QComboBox QAbstractItemView {
                background-color: #27272a;
                color: #ffffff;
                selection-background-color: #2563eb;
            }
            QLineEdit {
                border: 1px solid #52525b;
                border-radius: 6px;
                padding: 6px 10px;
                background-color: #3f3f46;
                color: #ffffff;
                font-size: 12px;
            }
            QRadioButton {
                color: #e4e4e7;
                font-size: 13px;
            }
            QRadioButton::indicator {
                width: 16px;
                height: 16px;
            }
        """)

        # Central Widget & Main Layout
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        # Header Section
        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)

        title_label = QLabel("Local Subtitle Generator", self)
        title_font = QFont()
        title_font.setPointSize(22)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #ffffff;")

        subtitle_label = QLabel(
            "Generate synced .srt subtitle files from videos 100% locally on your Mac.", self
        )
        subtitle_label.setStyleSheet("color: #a1a1aa; font-size: 13px;")

        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        main_layout.addLayout(header_layout)

        # File Selection Section (DropZone + Browse)
        self.drop_zone = DragDropArea(self)
        self.drop_zone.file_selected.connect(self.on_file_selected)

        browse_layout = QHBoxLayout()
        self.browse_btn = QPushButton("📁 Browse Video...", self)
        self.browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browse_btn.setStyleSheet("""
            QPushButton {
                background-color: #3f3f46;
                color: #ffffff;
                border: 1px solid #52525b;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #52525b;
                border-color: #3b82f6;
            }
        """)
        self.browse_btn.clicked.connect(self.open_file_dialog)

        self.selected_file_label = QLabel("No video file selected", self)
        self.selected_file_label.setStyleSheet("color: #a1a1aa; font-style: italic; font-size: 12px;")

        browse_layout.addWidget(self.browse_btn)
        browse_layout.addWidget(self.selected_file_label, 1)

        main_layout.addWidget(self.drop_zone)
        main_layout.addLayout(browse_layout)

        # Configuration Options Group (Model & Language)
        config_group = QGroupBox("Transcription Settings", self)
        config_layout = QHBoxLayout(config_group)
        config_layout.setSpacing(16)

        # Model Quality Dropdown
        model_vbox = QVBoxLayout()
        model_label = QLabel("Model Quality:", self)
        model_label.setStyleSheet("font-weight: normal; font-size: 12px; color: #d4d4d8;")
        self.model_combo = QComboBox(self)
        self.model_combo.addItems([
            "Balanced (medium ~1.5GB) - Recommended",
            "Fast (small ~480MB) - Faster speed",
            "Lightweight (tiny ~75MB) - Instant speed",
            "Accurate (large-v3-turbo ~1.6GB) - Best quality",
        ])
        self.model_combo.setCurrentIndex(0)
        self.model_combo.currentIndexChanged.connect(self.update_output_preview)

        model_vbox.addWidget(model_label)
        model_vbox.addWidget(self.model_combo)

        # Audio Language Dropdown (what language is spoken in the video)
        lang_vbox = QVBoxLayout()
        lang_label = QLabel("Audio Language:", self)
        lang_label.setStyleSheet("font-weight: normal; font-size: 12px; color: #d4d4d8;")
        self.lang_combo = QComboBox(self)
        self.lang_combo.addItems([
            "Auto Detect",
            "English",
            "Sinhala",
            "Tamil",
            "Hindi",
            "Spanish",
            "French",
            "German",
            "Japanese",
            "Chinese",
        ])
        self.lang_combo.setCurrentIndex(0)

        lang_vbox.addWidget(lang_label)
        lang_vbox.addWidget(self.lang_combo)

        # Subtitle Output Language Dropdown (translate output subtitles to this language)
        output_lang_vbox = QVBoxLayout()
        output_lang_label = QLabel("Subtitle Output Language:", self)
        output_lang_label.setStyleSheet("font-weight: normal; font-size: 12px; color: #d4d4d8;")
        self.output_lang_combo = QComboBox(self)
        self.output_lang_combo.setToolTip(
            "The language for the generated subtitle text.\n"
            "• English: Whisper translates any speech to English locally.\n"
            "• Other languages: Whisper transcribes in the detected spoken language.\n\n"
            "Note: Translation to non-English languages is no longer supported in offline mode."
        )
        self.output_lang_combo.addItems([
            "English", "Albanian", "Arabic", "Azerbaijani", "Basque", "Bengali", 
            "Bulgarian", "Catalan", "Chinese", "Chinese (traditional)", "Czech", 
            "Danish", "Dutch", "Esperanto", "Estonian", "Finnish", "French", 
            "Galician", "German", "Greek", "Hebrew", "Hindi", "Hungarian", 
            "Indonesian", "Irish", "Italian", "Japanese", "Korean", "Kyrgyz", 
            "Latvian", "Lithuanian", "Malay", "Norwegian", "Persian", "Polish", 
            "Portuguese", "Portuguese (Brazil)", "Romanian", "Russian", "Slovak", 
            "Slovenian", "Spanish", "Swahili", "Swedish", "Tagalog", "Thai", 
            "Turkish", "Ukranian", "Urdu", "Vietnamese"
        ])
        self.output_lang_combo.setCurrentIndex(0)  # Default: English

        output_lang_vbox.addWidget(output_lang_label)
        output_lang_vbox.addWidget(self.output_lang_combo)

        config_layout.addLayout(model_vbox, 1)
        config_layout.addLayout(lang_vbox, 1)
        config_layout.addLayout(output_lang_vbox, 1)

        main_layout.addWidget(config_group)

        # Output Location Group (Destination Folder)
        output_group = QGroupBox("Output Subtitle Destination", self)
        output_layout = QVBoxLayout(output_group)
        output_layout.setSpacing(10)

        self.radio_same_dir = QRadioButton("Save beside original video file (Default)", self)
        self.radio_same_dir.setChecked(True)
        self.radio_custom_dir = QRadioButton("Save to custom folder", self)

        self.output_bg = QButtonGroup(self)
        self.output_bg.addButton(self.radio_same_dir)
        self.output_bg.addButton(self.radio_custom_dir)
        self.output_bg.buttonToggled.connect(self.on_output_mode_changed)

        custom_folder_layout = QHBoxLayout()
        self.output_path_input = QLineEdit(self)
        self.output_path_input.setPlaceholderText("Select custom destination folder...")
        self.output_path_input.setReadOnly(True)
        self.output_path_input.setEnabled(False)

        self.browse_output_btn = QPushButton("Folder...", self)
        self.browse_output_btn.setEnabled(False)
        self.browse_output_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browse_output_btn.setStyleSheet("""
            QPushButton {
                background-color: #3f3f46;
                color: #ffffff;
                border: 1px solid #52525b;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #52525b;
            }
        """)
        self.browse_output_btn.clicked.connect(self.open_output_dir_dialog)

        custom_folder_layout.addWidget(self.output_path_input, 1)
        custom_folder_layout.addWidget(self.browse_output_btn)

        # Target SRT File Path Preview Label
        self.srt_preview_label = QLabel("Output SRT Preview: Select a video file to view destination path", self)
        self.srt_preview_label.setWordWrap(True)
        self.srt_preview_label.setStyleSheet("color: #60a5fa; font-size: 12px; font-weight: bold; padding-top: 2px;")

        output_layout.addWidget(self.radio_same_dir)
        output_layout.addWidget(self.radio_custom_dir)
        output_layout.addLayout(custom_folder_layout)
        output_layout.addWidget(self.srt_preview_label)

        main_layout.addWidget(output_group)

        # Action Buttons Layout (Generate SRT & Cancel)
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)

        self.generate_btn = QPushButton("✨ Generate SRT", self)
        self.generate_btn.setEnabled(False)
        self.generate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
            QPushButton:disabled {
                background-color: #3f3f46;
                color: #71717a;
            }
        """)
        self.generate_btn.clicked.connect(self.start_processing)

        self.cancel_btn = QPushButton("🛑 Cancel", self)
        self.cancel_btn.hide()
        self.cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #b91c1c;
            }
        """)
        self.cancel_btn.clicked.connect(self.cancel_processing)

        actions_layout.addWidget(self.generate_btn, 1)
        actions_layout.addWidget(self.cancel_btn)

        main_layout.addLayout(actions_layout)

        # Progress Section
        progress_vbox = QVBoxLayout()
        progress_vbox.setSpacing(6)

        self.progress_bar = QProgressBar(self)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #3f3f46;
                border-radius: 6px;
                text-align: center;
                background-color: #27272a;
                font-weight: bold;
                font-size: 12px;
                color: #ffffff;
            }
            QProgressBar::chunk {
                background-color: #2563eb;
                border-radius: 5px;
            }
        """)

        self.status_label = QLabel("Ready", self)
        self.status_label.setStyleSheet("color: #e4e4e7; font-size: 13px;")

        progress_vbox.addWidget(self.progress_bar)
        progress_vbox.addWidget(self.status_label)

        main_layout.addLayout(progress_vbox)

        # Open Output Folder Button (shown upon completion)
        self.open_folder_btn = QPushButton("📂 Open Folder Containing SRT File", self)
        self.open_folder_btn.hide()
        self.open_folder_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.open_folder_btn.setStyleSheet("""
            QPushButton {
                background-color: #059669;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #047857;
            }
        """)
        self.open_folder_btn.clicked.connect(self.open_output_folder)
        main_layout.addWidget(self.open_folder_btn)

        # Footer Privacy Note
        footer_label = QLabel("🔒 100% Local & Offline. No video, audio, or text is uploaded.", self)
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_label.setStyleSheet("color: #71717a; font-size: 11px; margin-top: 4px;")
        main_layout.addWidget(footer_label)

    def open_file_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Video File",
            "",
            "Video Files (*.mp4 *.mkv *.mov *.avi *.webm *.m4v)",
        )
        if file_path:
            self.on_file_selected(file_path)

    def on_file_selected(self, file_path: str):
        is_valid, err_msg = FileValidator.validate_file(file_path)
        if not is_valid:
            QMessageBox.critical(self, "Invalid File", err_msg)
            self.generate_btn.setEnabled(False)
            self.selected_file_path = None
            self.selected_file_label.setText("Selected file is invalid.")
            self.drop_zone.reset()
            self.srt_preview_label.setText("Output SRT Preview: Invalid file")
            return

        self.selected_file_path = Path(file_path)
        self.selected_file_label.setText(f"✓ {self.selected_file_path.name}")
        self.selected_file_label.setStyleSheet("color: #34d399; font-weight: bold; font-size: 12px;")
        self.drop_zone.set_file(file_path)
        self.generate_btn.setEnabled(True)
        self.open_folder_btn.hide()
        self.status_label.setText("Ready to generate subtitles.")
        self.progress_bar.setValue(0)

        self.update_output_preview()

    def on_output_mode_changed(self):
        use_custom = self.radio_custom_dir.isChecked()
        self.output_path_input.setEnabled(use_custom)
        self.browse_output_btn.setEnabled(use_custom)
        self.update_output_preview()

    def open_output_dir_dialog(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if folder:
            self.custom_output_dir = Path(folder)
            self.output_path_input.setText(folder)
            self.update_output_preview()

    def get_effective_output_dir(self) -> Path | None:
        if self.radio_custom_dir.isChecked() and self.custom_output_dir:
            return self.custom_output_dir
        if self.selected_file_path:
            return self.selected_file_path.parent
        return None

    def update_output_preview(self):
        if not self.selected_file_path:
            self.srt_preview_label.setText("Output SRT Preview: Select a video file to view destination path")
            return

        out_dir = self.get_effective_output_dir()
        if out_dir:
            srt_target = SRTWriter.generate_srt_path(self.selected_file_path, output_dir=out_dir, overwrite=False)
            self.srt_preview_label.setText(f"Target Output SRT: {srt_target}")

    def get_selected_model_name(self) -> str:
        idx = self.model_combo.currentIndex()
        if idx == 0:
            return "medium"
        elif idx == 1:
            return "small"
        elif idx == 2:
            return "tiny"
        elif idx == 3:
            return "large-v3-turbo"
        return "medium"

    def get_selected_language(self) -> str:
        text = self.lang_combo.currentText()
        if text == "Auto Detect":
            return "auto"
        return text

    def get_selected_output_language(self) -> str:
        """Return the selected subtitle output language (display name, lowercase)."""
        return self.output_lang_combo.currentText().lower()

    def start_processing(self):
        if not self.selected_file_path:
            return

        effective_out_dir = self.get_effective_output_dir()
        options = JobOptions(
            model_name=self.get_selected_model_name(),
            language=self.get_selected_language(),
            output_language=self.get_selected_output_language(),
            output_dir=effective_out_dir,
        )

        # Disable interactive elements during job execution
        self.generate_btn.setEnabled(False)
        self.browse_btn.setEnabled(False)
        self.model_combo.setEnabled(False)
        self.lang_combo.setEnabled(False)
        self.output_lang_combo.setEnabled(False)
        self.drop_zone.setEnabled(False)
        self.radio_same_dir.setEnabled(False)
        self.radio_custom_dir.setEnabled(False)
        self.browse_output_btn.setEnabled(False)
        self.cancel_btn.show()
        self.open_folder_btn.hide()

        self.progress_bar.setValue(0)
        self.status_label.setText("Starting job execution...")

        # Spawn Worker Thread
        self.worker = ProcessingWorker(self.selected_file_path, options, parent=self)
        self.worker.progress_updated.connect(self.on_progress_updated)
        self.worker.job_finished.connect(self.on_job_finished)
        self.worker.job_failed.connect(self.on_job_failed)
        self.worker.start()

    def cancel_processing(self):
        if self.worker:
            self.status_label.setText("Cancelling processing...")
            self.worker.cancel()

    def on_progress_updated(self, percent: float, status_message: str):
        self.progress_bar.setValue(int(percent))
        self.status_label.setText(status_message)

    def on_job_finished(self, job: ProcessingJob):
        self.reset_processing_ui()
        self.progress_bar.setValue(100)
        self.status_label.setText("🎉 Subtitles generated successfully!")
        self.last_generated_srt = job.srt_path

        if job.srt_path:
            self.open_folder_btn.setText(f"📂 Open Folder Containing '{job.srt_path.name}'")
            self.open_folder_btn.show()
            QMessageBox.information(
                self,
                "Subtitles Generated",
                f"Subtitles generated successfully!\n\nSaved to:\n{job.srt_path}",
            )

    def on_job_failed(self, error_message: str):
        self.reset_processing_ui()
        self.status_label.setText(f"❌ {error_message}")
        QMessageBox.critical(self, "Processing Failed", f"An error occurred:\n\n{error_message}")

    def reset_processing_ui(self):
        self.generate_btn.setEnabled(True)
        self.browse_btn.setEnabled(True)
        self.model_combo.setEnabled(True)
        self.lang_combo.setEnabled(True)
        self.output_lang_combo.setEnabled(True)
        self.drop_zone.setEnabled(True)
        self.radio_same_dir.setEnabled(True)
        self.radio_custom_dir.setEnabled(True)
        self.browse_output_btn.setEnabled(self.radio_custom_dir.isChecked())
        self.cancel_btn.hide()

    def open_output_folder(self):
        if self.last_generated_srt and self.last_generated_srt.exists():
            folder = str(self.last_generated_srt.parent)
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
