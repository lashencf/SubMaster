"""Custom widgets for PySide6 UI including Drag-and-Drop DropZone with High Contrast styling."""

from pathlib import Path
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QHBoxLayout,
    QWidget,
)
from app.services.file_validator import FileValidator, SUPPORTED_EXTENSIONS


class DragDropArea(QFrame):
    """Custom Drag & Drop target area for video files with High-Contrast dark/light support."""

    file_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setMinimumHeight(150)
        self.setFrameShape(QFrame.StyledPanel)
        self.setObjectName("DragDropArea")

        self.setup_ui()
        self.set_normal_style()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(8)

        # Icon
        self.icon_label = QLabel("🎬", self)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("font-size: 32px; background: transparent;")

        # Title
        self.title_label = QLabel("Drag & Drop Video File Here", self)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet(
            "font-weight: bold; font-size: 15px; color: #f4f4f5; background: transparent;"
        )

        # Subtitle
        supported_str = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        self.sub_label = QLabel(f"Supports: {supported_str}", self)
        self.sub_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sub_label.setStyleSheet(
            "font-size: 12px; color: #a1a1aa; background: transparent;"
        )

        # Selected File Label
        self.file_label = QLabel("", self)
        self.file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.file_label.setWordWrap(True)
        self.file_label.setStyleSheet("""
            font-weight: bold;
            font-size: 13px;
            color: #ecfdf5;
            background-color: #047857;
            border-radius: 6px;
            padding: 6px 12px;
        """)
        self.file_label.hide()

        layout.addWidget(self.icon_label)
        layout.addWidget(self.title_label)
        layout.addWidget(self.sub_label)
        layout.addWidget(self.file_label)

    def set_normal_style(self):
        self.setStyleSheet("""
            #DragDropArea {
                background-color: #27272a;
                border: 2px dashed #52525b;
                border-radius: 12px;
            }
            #DragDropArea:hover {
                border-color: #3b82f6;
                background-color: #1e293b;
            }
        """)

    def set_active_style(self):
        self.setStyleSheet("""
            #DragDropArea {
                background-color: #1e3a8a;
                border: 2px dashed #60a5fa;
                border-radius: 12px;
            }
        """)

    def set_error_style(self):
        self.setStyleSheet("""
            #DragDropArea {
                background-color: #451a1a;
                border: 2px dashed #f87171;
                border-radius: 12px;
            }
        """)

    def set_file(self, filepath: str):
        path = Path(filepath)
        self.file_label.setText(f"✓ Loaded: {path.name}")
        self.file_label.show()
        self.icon_label.setText("📹")
        self.title_label.setText("Video Loaded Successfully")
        self.title_label.setStyleSheet("font-weight: bold; font-size: 15px; color: #34d399; background: transparent;")

    def reset(self):
        self.file_label.setText("")
        self.file_label.hide()
        self.icon_label.setText("🎬")
        self.title_label.setText("Drag & Drop Video File Here")
        self.title_label.setStyleSheet("font-weight: bold; font-size: 15px; color: #f4f4f5; background: transparent;")
        self.set_normal_style()

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if len(urls) == 1:
                filepath = urls[0].toLocalFile()
                if FileValidator.is_supported_extension(filepath):
                    event.acceptProposedAction()
                    self.set_active_style()
                    return
        self.set_error_style()
        event.ignore()

    def dragLeaveEvent(self, event):
        self.set_normal_style()

    def dropEvent(self, event: QDropEvent):
        self.set_normal_style()
        urls = event.mimeData().urls()
        if urls:
            filepath = urls[0].toLocalFile()
            if FileValidator.is_supported_extension(filepath):
                self.set_file(filepath)
                self.file_selected.emit(filepath)
                event.acceptProposedAction()
