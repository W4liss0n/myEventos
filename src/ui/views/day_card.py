from dataclasses import dataclass, field
from typing import List, Optional

from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFrame,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QToolButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
import qtawesome as qta

from .day_event_item import DayEventItem, DayEventItemData


@dataclass
class DayEvent:
    title: str
    department: str
    time: str
    event_id: Optional[int] = None
    status: str = "Planejado"
    estimated_value: float = 0.0
    actual_value: float = 0.0


@dataclass
class DayData:
    day: int
    weekday: str
    events: List[DayEvent] = field(default_factory=list)
    is_other_month: bool = False
    month: int = 0
    year: int = 0


class DayCard(QWidget):
    """Card de um dia do mês com lista de eventos (sem valores)."""

    event_created = Signal(int, dict)
    event_updated = Signal(int, dict)

    def __init__(self, data: DayData, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._data = data
        self._event_widgets: List[QWidget] = []
        self._build_ui()
        self.set_data(data)

    def _build_ui(self) -> None:
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumWidth(0)
        self.setFixedHeight(200)
        self.setStyleSheet(
            """
            QFrame#card {
                background: palette(base);
                border: 0.5px solid palette(mid);
                border-radius: 0px;
            }
            QLabel#day {
                font-size: 20px;
                font-weight: 800;
            }
            QLabel#weekday {
                color: palette(mid);
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            QLabel.title { font-weight: 700; }
            QLabel.meta { color: palette(mid); }
            QLabel.status {
                padding: 2px 8px;
                border-radius: 8px;
                font-size: 11px;
                background: palette(alternate-base);
            }
            QToolButton#addBtn {
                min-width: 22px;
                max-width: 22px;
                min-height: 22px;
                max-height: 22px;
                padding: 0;
                margin: 0;
                border: 1px solid palette(mid);
                border-radius: 11px;
                background: palette(base);
            }
            QToolButton#addBtn:hover {
                background: palette(alternate-base);
            }
            QScrollArea { border: none; background: transparent; }
            QScrollArea > QWidget > QWidget { background: transparent; }
            """
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        card = QFrame(objectName="card", parent=self)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        header = QHBoxLayout()
        header.setSpacing(6)
        self.day_label = QLabel(objectName="day")
        self.weekday_label = QLabel(objectName="weekday")
        header.addWidget(self.day_label, 0, Qt.AlignVCenter)
        header.addWidget(self.weekday_label, 0, Qt.AlignVCenter)
        header.addStretch()
        self.add_button = QToolButton()
        self.add_button.setObjectName("addBtn")
        self.add_button.setCursor(Qt.PointingHandCursor)
        self.add_button.setIcon(qta.icon("fa5s.plus", color="#6b7280"))
        self.add_button.setIconSize(QSize(14, 14))
        self.add_button.setFixedSize(22, 22)
        self.add_button.setAutoRaise(False)
        self.add_button.setToolButtonStyle(Qt.ToolButtonIconOnly)
        self.add_button.clicked.connect(self._open_add_dialog)
        header.addWidget(self.add_button, 0, Qt.AlignRight | Qt.AlignVCenter)

        # Scroll area for events
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setStyleSheet("background: transparent;")
        events_wrapper = QWidget()
        events_wrapper.setStyleSheet("background: transparent;")
        self.events_layout = QVBoxLayout(events_wrapper)
        self.events_layout.setContentsMargins(0, 0, 0, 0)
        self.events_layout.setSpacing(6)
        self.events_layout.setAlignment(Qt.AlignTop)
        scroll.setWidget(events_wrapper)

        layout.addLayout(header)
        layout.addWidget(scroll)

        root.addWidget(card)

    def set_data(self, data: DayData) -> None:
        self._data = data
        self.day_label.setText(str(data.day))
        self.weekday_label.setText(data.weekday.upper())
        self._rebuild_events()
        self._apply_opacity(data.is_other_month)

    def _open_add_dialog(self) -> None:
        dialog = _AddEventDialog(self, self._data.day)
        if dialog.exec() == QDialog.Accepted:
            info = dialog.get_event_data()
            new_event = DayEvent(
                title=info["title"],
                department=info["department"],
                time=info["time"],
                status=info["status"],
                estimated_value=info["estimated_value"],
            )
            self._data.events.append(new_event)
            self._rebuild_events()
            self.event_created.emit(self._data.day, info)

    def _rebuild_events(self) -> None:
        for widget in self._event_widgets:
            widget.setParent(None)
        self._event_widgets = []
        while self.events_layout.count():
            item = self.events_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        if not self._data.events:
            empty = QLabel("Sem eventos")
            empty.setProperty("class", "meta")
            empty.setAlignment(Qt.AlignCenter)
            self.events_layout.setAlignment(Qt.AlignCenter)
            self.events_layout.addWidget(empty)
            return
        else:
            self.events_layout.setAlignment(Qt.AlignTop)

        for event in self._data.events:
            item = DayEventItem(
                DayEventItemData(
                    title=event.title,
                    department=event.department,
                    time=event.time,
                    event_id=event.event_id,
                    status=event.status,
                    estimated_value=event.estimated_value,
                    actual_value=event.actual_value,
                )
            )
            item.clicked.connect(lambda data=item._data: self._on_event_clicked(data))
            self.events_layout.addWidget(item)
            self._event_widgets.append(item)

    @staticmethod
    def _status_color(status: str) -> str:
        s = status.lower()
        if "cancel" in s:
            return "#ef4444"
        if "confirm" in s:
            return "#10b981"
        return "#f59e0b"

    def _apply_opacity(self, is_other_month: bool) -> None:
        effect = QGraphicsOpacityEffect(self)
        effect.setOpacity(0.45 if is_other_month else 1.0)
        self.setGraphicsEffect(effect)

    def _on_event_clicked(self, data: DayEventItemData) -> None:
        dialog = _ManageEventDialog(self, data)
        if dialog.exec() == QDialog.Accepted:
            updated = dialog.get_event_data()
            # Update in backing data
            for ev in self._data.events:
                if (
                    (ev.event_id is not None and ev.event_id == data.event_id)
                    or (ev.title == data.title and ev.time == data.time and ev.department == data.department)
                ):
                    ev.status = updated["status"]
                    ev.actual_value = updated["actual_value"]
                    updated["event_id"] = ev.event_id
                    break
            self._rebuild_events()
            self.event_updated.emit(self._data.day, updated)


class _AddEventDialog(QDialog):
    def __init__(self, parent: QWidget | None, day: int) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Novo evento - dia {day}")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Título do evento")
        self.department_input = QLineEdit()
        self.department_input.setPlaceholderText("Departamento")
        self.time_input = QLineEdit()
        self.time_input.setPlaceholderText("Ex.: 10:30h")
        self.status_input = QComboBox()
        self.status_input.addItems(["Planejado", "Confirmado", "Cancelado"])
        self.value_input = QDoubleSpinBox()
        self.value_input.setRange(0, 1_000_000)
        self.value_input.setDecimals(2)
        self.value_input.setSingleStep(100.0)
        self.value_input.setPrefix("R$ ")
        self.value_input.setAlignment(Qt.AlignRight)

        form = QVBoxLayout()
        form.setSpacing(6)
        for label_text, widget in [
            ("Título", self.title_input),
            ("Departamento", self.department_input),
            ("Horário", self.time_input),
            ("Status", self.status_input),
            ("Valor previsto", self.value_input),
        ]:
            row = QHBoxLayout()
            row.setSpacing(6)
            lab = QLabel(label_text)
            lab.setFixedWidth(90)
            row.addWidget(lab)
            row.addWidget(widget)
            form.addLayout(row)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)

        layout.addLayout(form)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        if not self.title_input.text().strip():
            self.title_input.setFocus()
            return
        if not self.department_input.text().strip():
            self.department_input.setFocus()
            return
        self.accept()

    def get_event_data(self) -> dict:
        return {
            "title": self.title_input.text().strip(),
            "department": self.department_input.text().strip(),
            "time": self.time_input.text().strip(),
            "status": self.status_input.currentText(),
            "estimated_value": self.value_input.value(),
        }


class _ManageEventDialog(QDialog):
    def __init__(self, parent: QWidget | None, data: DayEventItemData) -> None:
        super().__init__(parent)
        self.setWindowTitle("Detalhes do evento")
        self._data = data
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        title = QLabel(data.title)
        title.setStyleSheet("font-weight: 700;")
        info = QLabel(f"{data.department} • {data.time}h")
        info.setStyleSheet("color: palette(mid);")

        self.status_input = QComboBox()
        self.status_input.addItems(["Planejado", "Confirmado", "Cancelado"])
        if data.status:
            idx = self.status_input.findText(data.status)
            if idx >= 0:
                self.status_input.setCurrentIndex(idx)

        self.actual_input = QDoubleSpinBox()
        self.actual_input.setRange(0, 1_000_000)
        self.actual_input.setDecimals(2)
        self.actual_input.setSingleStep(100.0)
        self.actual_input.setPrefix("R$ ")
        self.actual_input.setAlignment(Qt.AlignRight)
        self.actual_input.setValue(max(0.0, data.actual_value))

        form = QVBoxLayout()
        form.setSpacing(6)
        for label_text, widget in [
            ("Status", self.status_input),
            ("Valor gasto (real)", self.actual_input),
        ]:
            row = QHBoxLayout()
            row.setSpacing(6)
            lab = QLabel(label_text)
            lab.setFixedWidth(120)
            row.addWidget(lab)
            row.addWidget(widget)
            form.addLayout(row)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(title)
        layout.addWidget(info)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        if self.status_input.currentText() == "Confirmado" and self.actual_input.value() < 0:
            self.actual_input.setFocus()
            return
        self.accept()

    def get_event_data(self) -> dict:
        return {
            "status": self.status_input.currentText(),
            "actual_value": self.actual_input.value(),
        }
