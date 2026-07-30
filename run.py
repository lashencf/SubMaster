"""Main application launcher supporting both PySide6 GUI and CLI mode."""

import sys


def main():
    # If command-line arguments are passed, redirect to CLI main
    if len(sys.argv) > 1:
        from app.cli import main as cli_main
        cli_main()
    else:
        # Otherwise launch PySide6 Desktop GUI
        from PySide6.QtWidgets import QApplication
        from app.ui.main_window import MainWindow

        app = QApplication(sys.argv)
        app.setApplicationName("Local Subtitle Generator")
        
        window = MainWindow()
        window.show()
        
        sys.exit(app.exec())


if __name__ == "__main__":
    main()
