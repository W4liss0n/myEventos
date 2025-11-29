from dataclasses import dataclass
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QSizePolicy,
    QWidget,
)


@dataclass
class DayEventItemData:
    title: str
    department: str
    time: str
    event_id: Optional[int] = None
    status: str = "Planejado"
    estimated_value: float = 0.0
    actual_value: float = 0.0


class DayEventItem(QWidget):
    """Item compacto para eventos dentro do card de dia."""
    clicked = Signal(object)

    def __init__(self, data: DayEventItemData, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._data = data
        self._build_ui()
        self.set_data(data)

    def _build_ui(self) -> None:
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.setStyleSheet(
            """
            QFrame#event {
                background: transparent;
                border: 1px solid palette(mid);
                border-radius: 12px;
            }
            QLabel.title { font-weight: 700; background: transparent; }
            QLabel.meta { color: palette(mid); background: transparent; }
            QLabel#status { background: transparent; }
            """
        )

        card = QFrame(objectName="event", parent=self)
        layout = QGridLayout(card)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(6)

        self.title_label = QLabel()
        self.title_label.setProperty("class", "title")
        self.info_label = QLabel()
        self.info_label.setProperty("class", "meta")
        self.status_label = QLabel(objectName="status")
        self.status_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.title_label, 0, 0, 1, 1)
        layout.addWidget(self.status_label, 0, 1, 1, 1, Qt.AlignRight)
        layout.addWidget(self.info_label, 1, 0, 1, 2)

        outer = QGridLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(card, 0, 0)

    def set_data(self, data: DayEventItemData) -> None:
        self._data = data
        self.title_label.setText(data.title)
        self.info_label.setText(f"{data.department}  •  {data.time}h")
        self._apply_status(data.status)

    def mouseReleaseEvent(self, event) -> None:  # type: ignore[override]
        self.clicked.emit(self._data)
        super().mouseReleaseEvent(event)

    def _apply_status(self, status: str) -> None:
        color = self._status_color(status)
        self.status_label.setText(status)
        self.status_label.setStyleSheet(
            (
                f"background: {color}; color: white; padding: 4px 10px; "
                f"border-radius: 10px; font-size: 11px; border: 1px solid {color};"
            )
        )

    @staticmethod
    def _status_color(status: str) -> str:
        s = status.lower()
        if "cancel" in s:
            return "#ef4444"
        if "confirm" in s:
            return "#10b981"
        return "#f59e0b"
