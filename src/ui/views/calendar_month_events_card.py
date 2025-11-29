from dataclasses import dataclass, field
from typing import List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QSizePolicy, QWidget, QScrollArea, QHBoxLayout

from .calendar_event_card import CalendarEventData
from .month_event_item import MonthEventItem, MonthEventItemData


@dataclass
class CalendarMonthEventsData:
    month_label: str
    events: List[CalendarEventData] = field(default_factory=list)


class CalendarMonthEventsCard(QWidget):
    """Card que agrupa eventos por mês (sem valores financeiros)."""

    def __init__(self, data: CalendarMonthEventsData, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._data = data
        self._event_widgets: List[MonthEventItem] = []
        self._build_ui()
        self.set_data(data)

    def _build_ui(self) -> None:
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.setFixedHeight(280)  # altura uniforme; lista interna rola se necessário
        self.setStyleSheet(
            """
            QFrame#card {
                background: palette(base);
                border: 1px solid palette(mid);
                border-radius: 12px;
            }
            QLabel#month {
                font-size: 16px;
                font-weight: 700;
            }
            QLabel#count {
                color: palette(mid);
                font-size: 12px;
            }
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }
            """
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        card = QFrame(objectName="card", parent=self)
        self._card_layout = QVBoxLayout(card)
        self._card_layout.setContentsMargins(12, 12, 12, 12)
        self._card_layout.setSpacing(12)

        self.month_label = QLabel(objectName="month")
        self.count_label = QLabel(objectName="count")
        header = QHBoxLayout()
        header.setSpacing(6)
        header.addWidget(self.month_label)
        header.addWidget(self.count_label)
        header.addStretch()

        # Scroll interno para eventos
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        events_wrapper = QWidget()
        self._events_container = QVBoxLayout(events_wrapper)
        self._events_container.setContentsMargins(0, 0, 0, 0)
        self._events_container.setSpacing(8)
        self._events_container.setAlignment(Qt.AlignTop)
        scroll.setWidget(events_wrapper)

        self._card_layout.addLayout(header)
        self._card_layout.addWidget(scroll)

        root.addWidget(card)

    def set_data(self, data: CalendarMonthEventsData) -> None:
        self._data = data
        self.month_label.setText(data.month_label)
        count = len(data.events)
        suffix = "evento" if count == 1 else "eventos"
        self.count_label.setText(f"{count} {suffix}")
        self._rebuild_events()

    def _rebuild_events(self) -> None:
        # remove previous widgets
        for widget in self._event_widgets:
            widget.setParent(None)
        self._event_widgets = []

        while self._events_container.count():
            item = self._events_container.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        for event in self._data.events:
            item = MonthEventItem(
                MonthEventItemData(
                    day=event.day,
                    month=event.month,
                    title=event.title,
                    responsible=event.responsible,
                    status=event.status,
                )
            )
            self._event_widgets.append(item)
            self._events_container.addWidget(item)

        if not self._data.events:
            placeholder = QLabel("Sem eventos neste mês.")
            placeholder.setStyleSheet("color: palette(mid);")
            self._events_container.addWidget(placeholder)
