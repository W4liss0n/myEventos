from dataclasses import dataclass
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


@dataclass
class MonthEventItemData:
    day: int
    month: str
    title: str
    responsible: str
    status: str = "Planejado"


class MonthEventItem(QWidget):
    """Item compacto de evento para o card mensal (dia + título + responsável + status)."""

    def __init__(self, data: MonthEventItemData, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._data = data
        self._build_ui()
        self.set_data(data)

    def _build_ui(self) -> None:
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.setStyleSheet(
            """
            QFrame#event {
                background: palette(base);
                border: 1px solid palette(mid);
                border-radius: 12px;
            }
            QLabel#day {
                font-size: 18px;
                font-weight: 800;
                color: palette(highlight);
            }
            QLabel.title { font-weight: 700; background: transparent; }
            QLabel.meta { color: palette(mid); background: transparent; }
            QLabel#status { background: transparent; }
            QFrame#accent {
                background: palette(highlight);
                border-radius: 3px;
            }
            """
        )

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        card = QFrame(objectName="event", parent=self)
        layout = QHBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(10)

        accent = QFrame(objectName="accent")
        accent.setFixedWidth(4)
        accent.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        layout.addWidget(accent)

        self.day_label = QLabel(objectName="day")
        self.day_label.setAlignment(Qt.AlignCenter)
        self.day_label.setFixedWidth(40)
        date_box = QVBoxLayout()
        date_box.setContentsMargins(0, 0, 0, 0)
        date_box.setSpacing(0)
        date_box.addStretch()
        date_box.addWidget(self.day_label, 0, Qt.AlignHCenter)
        date_box.addStretch()

        self.title_label = QLabel()
        self.title_label.setProperty("class", "title")
        self.resp_label = QLabel()
        self.resp_label.setProperty("class", "meta")

        self.status_label = QLabel(objectName="status")
        self.status_label.setAlignment(Qt.AlignCenter)

        content = QVBoxLayout()
        content.setSpacing(4)
        content.addWidget(self.title_label)
        content.addWidget(self.resp_label)

        layout.addLayout(date_box)
        layout.setAlignment(date_box, Qt.AlignVCenter)
        layout.addLayout(content, stretch=1)
        layout.setAlignment(content, Qt.AlignVCenter)
        layout.addWidget(self.status_label)
        layout.setAlignment(self.status_label, Qt.AlignRight | Qt.AlignVCenter)

        root.addWidget(card)

    def set_data(self, data: MonthEventItemData) -> None:
        self._data = data
        self.day_label.setText(str(data.day))
        self.title_label.setText(data.title)
        self.resp_label.setText(f"Responsável: {data.responsible}")
        self._apply_status(data.status)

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
