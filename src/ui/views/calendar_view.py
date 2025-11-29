from functools import partial
from typing import Dict, List, Optional
from datetime import date
from decimal import Decimal

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .day_card import DayCard, DayData, DayEvent
from .calendar_month_events_card import CalendarMonthEventsCard, CalendarMonthEventsData
from .calendar_event_card import CalendarEventData
from src.application.services import EventoService, MONTH_LABELS, month_range


class CalendarView(QWidget):
    """Navegação por meses -> dias (sem valores financeiros)."""

    events_changed = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._month_cards: List[CalendarMonthEventsCard] = []
        self._day_cards: List[DayCard] = []
        self._month_grid: QGridLayout | None = None
        self._day_grid: QGridLayout | None = None
        self._stack = QStackedWidget()
        self._title = QLabel("Calendário mensal (modelo)")
        self._subtitle = QLabel("Um card por mês com lista de eventos; clique para ver os dias.")
        self._back_btn = QPushButton("Voltar para meses")
        self._days_by_month: Dict[str, List[DayData]] = {}
        self._evento_service = EventoService()
        self._current_year = date.today().year
        self._current_month_label: str | None = None
        self._build_ui()
        self._init_days_data()
        self._render_months()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(12)

        self._title.setStyleSheet("font-size: 18px; font-weight: 700;")
        self._subtitle.setStyleSheet("color: palette(mid);")

        header = QHBoxLayout()
        header.setSpacing(10)
        self._back_btn.clicked.connect(self._render_months)
        self._back_btn.setVisible(False)
        header.addWidget(self._title)
        header.addStretch()
        header.addWidget(self._back_btn)

        # Página de meses
        months_container = QWidget()
        months_grid = QGridLayout(months_container)
        months_grid.setContentsMargins(0, 0, 0, 0)
        months_grid.setSpacing(12)
        self._month_grid = months_grid
        months_scroll = QScrollArea()
        months_scroll.setWidgetResizable(True)
        months_scroll.setWidget(months_container)

        # Página de dias
        days_container = QWidget()
        days_grid = QGridLayout(days_container)
        days_grid.setContentsMargins(0, 0, 0, 0)
        days_grid.setSpacing(0)
        self._day_grid = days_grid
        days_scroll = QScrollArea()
        days_scroll.setWidgetResizable(True)
        days_scroll.setWidget(days_container)

        self._stack.addWidget(months_scroll)  # index 0
        self._stack.addWidget(days_scroll)    # index 1

        root.addLayout(header)
        root.addWidget(self._subtitle)
        root.addWidget(self._stack)

    def _init_days_data(self) -> None:
        """Inicializa estrutura de dados dos dias para cada mês, reutilizando nas edições."""
        self._days_by_month = {}
        for idx, month_data in enumerate(self._load_months_data(), start=1):
            self._days_by_month[month_data.month_label] = self._build_days_for_month(idx, month_data.events)

    def _load_months_data(self) -> List[CalendarMonthEventsData]:
        months: List[CalendarMonthEventsData] = []
        for idx, label in enumerate(MONTH_LABELS, start=1):
            events = self._evento_service.list_by_month(self._current_year, idx)
            mapped = [
                CalendarEventData(
                    day=ev.data.day,
                    month=label,
                    title=ev.descricao,
                    responsible=ev.responsavel,
                    status=ev.status,
                )
                for ev in events
            ]
            months.append(CalendarMonthEventsData(label, mapped))
        return months

    def _render_months(self) -> None:
        if self._month_grid is None:
            return
        # clear
        while self._month_grid.count():
            item = self._month_grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
        self._month_cards = []

        columns = 3
        for idx, data in enumerate(self._load_months_data()):
            row = idx // columns
            col = idx % columns
            card = CalendarMonthEventsCard(data)
            card.setCursor(Qt.PointingHandCursor)
            card.mouseReleaseEvent = partial(self._on_month_clicked, month=data.month_label)
            self._month_cards.append(card)
            self._month_grid.addWidget(card, row, col)

        self._title.setText("Calendário mensal (modelo)")
        self._subtitle.setText("Um card por mês; clique para ver os dias.")
        self._back_btn.setVisible(False)
        self._stack.setCurrentIndex(0)

    def _render_days(self, month_label: str) -> None:
        self._current_month_label = month_label
        month_idx = MONTH_LABELS.index(month_label) + 1 if month_label in MONTH_LABELS else 1
        days = self._build_days_for_month(month_idx, self._evento_service.list_by_month(self._current_year, month_idx))
        self._days_by_month[month_label] = days
        self._render_days_grid(days)
        self._title.setText(f"Dias de {month_label} ({self._current_year})")
        self._subtitle.setText("Cada dia com eventos (título + responsável).")
        self._back_btn.setVisible(True)
        self._stack.setCurrentIndex(1)

    def _on_month_clicked(self, event, month: str) -> None:  # type: ignore[override]
        self._render_days(month)

    def _on_day_event_changed(self, *_args, **_kwargs) -> None:
        self.events_changed.emit()

    def _render_days_grid(self, days: List[DayData]) -> None:
        if self._day_grid is None:
            return
        while self._day_grid.count():
            item = self._day_grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
        self._day_cards = []

        if self._day_grid:
            for col in range(7):
                self._day_grid.setColumnStretch(col, 1 if col < 6 else 0.5)

        rows = self._arrange_by_week(days)
        for r, row_data in enumerate(rows):
            for c, day in enumerate(row_data):
                if day is None:
                    filler = QWidget()
                    filler.setFixedHeight(220)
                    self._day_grid.addWidget(filler, r, c)
                    continue
                card = DayCard(day)
                if day.is_other_month:
                    card.add_button.setEnabled(False)
                card.event_created.connect(partial(self._handle_event_created, day=day))
                card.event_updated.connect(partial(self._handle_event_updated, day=day))
                self._day_cards.append(card)
                self._day_grid.addWidget(card, r, c)

    def _build_days_for_month(self, month_idx: int, events: List) -> List[DayData]:
        _, total_days = month_range(self._current_year, month_idx)
        events_map: Dict[int, List[DayEvent]] = {}
        for ev in events:
            # Aceita tanto modelos ORM (com .data) quanto CalendarEventData (com .day)
            day_number = getattr(ev, "data", None).day if getattr(ev, "data", None) else getattr(ev, "day", 0)
            if not day_number:
                continue
            day_events = events_map.setdefault(day_number, [])
            day_events.append(
                DayEvent(
                    title=getattr(ev, "descricao", getattr(ev, "title", "")),
                    department=getattr(ev, "responsavel", getattr(ev, "responsible", "")),
                    time=getattr(ev, "hora", getattr(ev, "time", "")) or "",
                    event_id=getattr(ev, "id", None),
                    status=getattr(ev, "status", "Planejado"),
                    estimated_value=float(getattr(ev, "valor_previsto", getattr(ev, "estimated_value", 0)) or 0),
                    actual_value=float(getattr(ev, "valor_concreto", getattr(ev, "actual_value", 0)) or 0),
                )
            )

        start_idx, total_days = month_range(self._current_year, month_idx)
        start_label = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"][start_idx]
        return self._generate_month_days(start_label, total_days, events_map, month_idx, self._current_year)

    def _generate_month_days(
        self, start_weekday: str, total_days: int, events_map: Dict[int, List[DayEvent]], month_idx: int, year: int
    ) -> List[DayData]:
        start_idx = self._weekday_index(start_weekday) or 0
        order = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
        days: List[DayData] = []
        for day in range(1, total_days + 1):
            weekday = order[(start_idx + day - 1) % 7]
            events = events_map.get(day, [])
            days.append(DayData(day, weekday, events=events, month=month_idx, year=year))
        return days

    @staticmethod
    def _weekday_index(name: str) -> Optional[int]:
        order = ["seg", "ter", "qua", "qui", "sex", "sab", "sáb", "dom"]
        key = name.lower()[:3]
        for idx, label in enumerate(order):
            if key == label[:3]:
                return 6 if "dom" in label else idx
        return None

    def _arrange_by_week(self, days: List[DayData]) -> List[List[Optional[DayData]]]:
        if not days:
            return []

        day_map: Dict[int, DayData] = {d.day: d for d in days}
        max_day = max(day_map.keys())

        # Coluna inicial baseada no dia 1; se não houver, assume segunda (0).
        start_col = 0
        first_day = day_map.get(1)
        if first_day:
            idx = self._weekday_index(first_day.weekday)
            if idx is not None:
                start_col = idx

        # Preenche dias do mês anterior para ocupar o início da semana.
        cells: List[Optional[DayData]] = []
        prev_label_map = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
        if start_col > 0:
            base = 31
            for col in range(start_col):
                day_num = base - (start_col - 1 - col)
                weekday = prev_label_map[col]
                cells.append(DayData(day=day_num, weekday=weekday, events=[], is_other_month=True))

        # Dias do mês atual
        for day_num in range(1, max_day + 1):
            cells.append(day_map.get(day_num))

        # Completa com dias do próximo mês até fechar a última semana
        next_day = 1
        next_start_col = len(cells) % 7
        if next_start_col != 0:
            for col in range(next_start_col, 7):
                weekday = prev_label_map[col]
                cells.append(DayData(day=next_day, weekday=weekday, events=[], is_other_month=True))
                next_day += 1

        rows: List[List[Optional[DayData]]] = []
        for i in range(0, len(cells), 7):
            rows.append(cells[i : i + 7])
        return rows

    def update_cards(self, data: List[DayData]) -> None:
        self._render_days_grid(data)

    def month_summaries(self) -> List[Dict[str, float | int | str]]:
        """Retorna lista com resumo por mês: planned, actual, events."""
        return self._evento_service.summaries_by_month(self._current_year)

    def _handle_event_created(self, _day_number: int, info: dict, day: DayData) -> None:
        month_idx = day.month or (MONTH_LABELS.index(self._current_month_label) + 1 if self._current_month_label else 1)
        self._evento_service.create_event(
            self._current_year,
            month_idx,
            day.day,
            titulo=info.get("title", ""),
            responsavel=info.get("department", ""),
            status=info.get("status", "Planejado"),
            hora=info.get("time", ""),
            valor_previsto=Decimal(str(info.get("estimated_value", 0))),
        )
        self._render_days(self._current_month_label or MONTH_LABELS[month_idx - 1])
        self.events_changed.emit()

    def _handle_event_updated(self, _day_number: int, info: dict, day: DayData) -> None:
        event_id = info.get("event_id")
        if event_id:
            self._evento_service.update_event(
                event_id,
                status=info.get("status"),
                valor_concreto=Decimal(str(info.get("actual_value", 0))),
            )
        self._render_days(self._current_month_label or MONTH_LABELS[(day.month or 1) - 1])
        self.events_changed.emit()
