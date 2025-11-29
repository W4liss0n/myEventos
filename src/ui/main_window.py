from typing import Dict, Optional

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QLabel, QMainWindow, QStackedWidget, QToolBar, QVBoxLayout, QWidget
import qtawesome as qta

from src.ui.views.calendar_view import CalendarView
from src.ui.views.reports_view import ReportsView
from src.ui.views.finance_view import FinanceView
from src.ui.views.month_card import MonthCardData


class PlaceholderView(QWidget):
    """Tela simples para manter espaços reservados enquanto as telas finais são construídas."""

    def __init__(self, title: str, description: Optional[str] = None) -> None:
        super().__init__()
        layout = QVBoxLayout()

        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        title_label.setStyleSheet("font-size: 20px; font-weight: 600;")

        desc_label = QLabel(description or "Tela em construção.")
        desc_label.setWordWrap(True)
        desc_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        desc_label.setStyleSheet("color: #555;")

        layout.addWidget(title_label)
        layout.addWidget(desc_label)
        layout.addStretch()

        self.setLayout(layout)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("myEventos")
        self.resize(1200, 800)

        self.stack = QStackedWidget()
        self.views: Dict[str, QWidget] = {
            "config": PlaceholderView("Configurações", "Cargos, valores e orçamento mensal."),
            "calendar": CalendarView(),
            "finance": FinanceView(),
            "reports": ReportsView(),
        }
        for view in self.views.values():
            self.stack.addWidget(view)
        self.setCentralWidget(self.stack)

        self._toolbar_actions: Dict[str, QAction] = {}
        self._icons: Dict[str, QIcon] = self._load_icons()
        self._build_toolbar()
        self._navigate("calendar")
        self._connect_data_sources()

    def _load_icons(self) -> Dict[str, QIcon]:
        return {
            "config": qta.icon("fa6s.gear"),
            "calendar": qta.icon("fa6s.calendar-days"),
            "finance": qta.icon("fa6s.wallet"),
            "reports": qta.icon("fa6s.chart-column"),
        }

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Navegação")
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        toolbar.setIconSize(QSize(18, 18))
        self.addToolBar(Qt.LeftToolBarArea, toolbar)

        actions = [
            ("Configurações", "config"),
            ("Calendário", "calendar"),
            ("Financeiro", "finance"),
            ("Relatórios", "reports"),
        ]

        for text, key in actions:
            action = QAction(self._icons.get(key), text, self)
            action.setCheckable(True)
            action.triggered.connect(lambda checked=False, name=key: self._navigate(name))
            toolbar.addAction(action)
            self._toolbar_actions[key] = action

    def _navigate(self, key: str) -> None:
        widget = self.views.get(key)
        if widget is None:
            return

        self.stack.setCurrentWidget(widget)
        for name, action in self._toolbar_actions.items():
            action.setChecked(name == key)

    def _connect_data_sources(self) -> None:
        finance = self.views.get("finance")
        reports = self.views.get("reports")
        calendar = self.views.get("calendar")
        if isinstance(finance, FinanceView) and isinstance(reports, ReportsView):
            finance.budgets_changed.connect(lambda: self._update_reports(finance, reports, calendar))
        if isinstance(calendar, CalendarView) and isinstance(reports, ReportsView):
            calendar.events_changed.connect(lambda: self._update_reports(finance, reports, calendar))
        self._update_reports(finance, reports, calendar)

    def _update_reports(
        self, finance: FinanceView | QWidget | None, reports: ReportsView | QWidget | None, calendar: CalendarView | QWidget | None
    ) -> None:
        if not isinstance(finance, FinanceView) or not isinstance(reports, ReportsView):
            return

        finance_data = finance.get_values()
        budgets = finance_data.get("totais_mes", [0.0] * 12)
        months_labels = getattr(finance, "months", [f"M{i+1}" for i in range(12)])

        planned_map: Dict[str, Dict[str, float | int]] = {}
        if isinstance(calendar, CalendarView):
            for summary in calendar.month_summaries():
                key = summary["month"][:3].capitalize()
                planned_map[key] = {
                    "planned": float(summary["planned"]),
                    "actual": float(summary["actual"]),
                    "events": int(summary["events"]),
                }

        cards = []
        for idx, label in enumerate(months_labels):
            key = label[:3].capitalize()
            planned = planned_map.get(key, {}).get("planned", 0.0)
            actual = planned_map.get(key, {}).get("actual", 0.0)
            events = planned_map.get(key, {}).get("events", 0)
            cards.append(
                MonthCardData(
                    month_label=label,
                    budget=budgets[idx] if idx < len(budgets) else 0.0,
                    planned=planned if isinstance(planned, float) else 0.0,
                    actual=actual if isinstance(actual, float) else 0.0,
                    events=events if isinstance(events, int) else 0,
                )
            )
        reports.update_cards(cards)
