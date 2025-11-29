from dataclasses import dataclass
from typing import Dict

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication


@dataclass(frozen=True)
class ThemeColors:
    background: str
    surface: str
    text_primary: str
    text_secondary: str
    accent: str
    accent_subtle: str
    border: str


THEMES: Dict[str, ThemeColors] = {
    "light": ThemeColors(
        background="#f7f9fc",
        surface="#ffffff",
        text_primary="#1f2933",
        text_secondary="#52606d",
        accent="#2d7ff9",
        accent_subtle="#e5efff",
        border="#d8e2ef",
    ),
    "dark": ThemeColors(
        background="#0f172a",
        surface="#111827",
        text_primary="#e5e7eb",
        text_secondary="#9ca3af",
        accent="#60a5fa",
        accent_subtle="#1e3a8a",
        border="#1f2937",
    ),
}


def _build_palette(colors: ThemeColors) -> QPalette:
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(colors.background))
    palette.setColor(QPalette.Base, QColor(colors.surface))
    palette.setColor(QPalette.AlternateBase, QColor(colors.background))
    palette.setColor(QPalette.Button, QColor(colors.surface))
    palette.setColor(QPalette.ButtonText, QColor(colors.text_primary))
    palette.setColor(QPalette.WindowText, QColor(colors.text_primary))
    palette.setColor(QPalette.Text, QColor(colors.text_primary))
    palette.setColor(QPalette.ToolTipBase, QColor(colors.surface))
    palette.setColor(QPalette.ToolTipText, QColor(colors.text_primary))
    palette.setColor(QPalette.Highlight, QColor(colors.accent))
    palette.setColor(QPalette.HighlightedText, QColor(colors.surface))
    return palette


def _build_stylesheet(colors: ThemeColors) -> str:
    return f"""
    QMainWindow, QWidget {{
        background-color: {colors.background};
        color: {colors.text_primary};
    }}
    QLabel {{
        color: {colors.text_primary};
    }}
    QToolBar {{
        background: {colors.surface};
        border-right: 1px solid {colors.border};
        padding: 4px;
    }}
    QToolBar QToolButton {{
        color: {colors.text_primary};
        padding: 8px 10px;
        border-radius: 6px;
    }}
    QToolBar QToolButton:hover {{
        background: {colors.accent_subtle};
    }}
    QToolBar QToolButton:checked {{
        background: {colors.accent};
        color: {colors.surface};
    }}
    QStackedWidget {{
        background: {colors.surface};
        border-left: 1px solid {colors.border};
    }}
    """


def apply_theme(app: QApplication, theme_name: str = "light") -> str:
    """Apply theme to the given QApplication. Returns the resolved theme name."""
    colors = THEMES.get(theme_name, THEMES["light"])
    app.setPalette(_build_palette(colors))
    app.setStyleSheet(_build_stylesheet(colors))
    return "light" if colors is THEMES["light"] else theme_name
