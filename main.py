import sys

from PySide6.QtWidgets import QApplication

from src.ui.main_window import MainWindow
from src.ui.theme import apply_theme
from src.infrastructure.db import init_db


def main() -> None:
    init_db()
    app = QApplication(sys.argv)
    apply_theme(app, "light")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
