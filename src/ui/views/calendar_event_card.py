from dataclasses import dataclass
from typing import Optional

from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


@dataclass
class CalendarEventData:
    day: int
    month: str  # ex.: "Jan"
    title: str
    responsible: str
    status: str  # ex.: "Planejado", "Confirmado", "Cancelado"


class CalendarEventCard(QWidget):
    """Item de lista para eventos futuros (sem valores financeiros)."""

    def __init__(self, data: CalendarEventData, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._data = data
        self._build_ui()
        self.set_data(data)

    def _build_ui(self) -> None:
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.setStyleSheet(
            """
            QFrame#card {
                background: palette(base);
                border: 1px solid palette(mid);
                border-radius: 10px;
            }
            QLabel#date {
                font-weight: 700;
                font-size: 16px;
            }
            QLabel#month {
                color: palette(mid);
                font-size: 11px;
                text-transform: uppercase;
            }
            QLabel#status {
                padding: 2px 8px;
                border-radius: 8px;
                font-size: 11px;
                background: palette(alternate-base);
            }
            QLabel.title { font-weight: 700; }
            QLabel.meta { color: palette(mid); }
            """
        )

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        card = QFrame(objectName="card", parent=self)
        layout = QHBoxLayout(card)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(12)

        # Coluna de data
        date_col = QVBoxLayout()
        date_col.setSpacing(0)
        self.day_label = QLabel(objectName="date")
        self.month_label = QLabel(objectName="month")
        date_col.addWidget(self.day_label)
        date_col.addWidget(self.month_label)
        date_col.addStretch()

        # Conteúdo principal
        content = QVBoxLayout()
        content.setSpacing(4)

        header = QHBoxLayout()
        header.setSpacing(6)
        self.title_label = QLabel()
        self.title_label.setProperty("class", "title")
        self.status_label = QLabel(objectName="status")
        self.status_label.setWordWrap(True)
        header.addWidget(self.title_label)
        header.addStretch()
        header.addWidget(self.status_label)

        self.resp_label = QLabel()
        self.resp_label.setProperty("class", "meta")

        content.addLayout(header)
        content.addWidget(self.resp_label)

        layout.addLayout(date_col)
        layout.addLayout(content, stretch=1)

        root.addWidget(card)

    def set_data(self, data: CalendarEventData) -> None:
        self._data = data
        self.day_label.setText(str(data.day))
        self.month_label.setText(data.month.upper())
        self.title_label.setText(data.title)
        self.resp_label.setText(f"Responsável: {data.responsible}")
        self._update_status(data.status)

    def _update_status(self, status: str) -> None:
        status_norm = status.lower()
        if "cancel" in status_norm:
            color = "#ef4444"
        elif "confirm" in status_norm:
            color = "#10b981"
        else:
            color = "#f59e0b"
        bg = f"{color}20"
        self.status_label.setText(status)
        self.status_label.setStyleSheet(
            f"background: {bg}; color: {color}; padding: 2px 8px; border-radius: 8px;"
        )
