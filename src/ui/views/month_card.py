from dataclasses import dataclass
from typing import Optional

from PySide6.QtGui import QPalette
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QSizePolicy,
    QSpacerItem,
    QVBoxLayout,
    QWidget,
)


@dataclass
class MonthCardData:
    month_label: str
    budget: float
    planned: float
    actual: float
    events: int = 0


class MonthCard(QWidget):
    """Card de resumo mensal: orçamento, previsto e realizado."""

    def __init__(self, data: MonthCardData, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._data = data
        self._build_ui()
        self.set_data(data)

    def _build_ui(self) -> None:
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.setMinimumWidth(260)
        self.setStyleSheet(
            """
            QWidget#card {
                background: palette(base);
                border: 1px solid palette(mid);
                border-radius: 10px;
            }
            QLabel#month { font-size: 16px; font-weight: 700; }
            QLabel#status, QLabel#chip {
                padding: 4px 8px;
                border-radius: 8px;
                font-size: 11px;
                background: palette(alternate-base);
            }
            QLabel#budget_label { font-weight: 600; }
            QLabel.value { font-weight: 600; }
            QProgressBar {
                border: 1px solid palette(midlight);
                border-radius: 6px;
                height: 12px;
                background: palette(alternate-base);
            }
            QProgressBar::chunk { border-radius: 6px; }
            """
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        card_container = QFrame(objectName="card", parent=self)
        card_layout = QVBoxLayout(card_container)
        card_layout.setContentsMargins(12, 12, 12, 12)
        card_layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(6)
        self.month_label = QLabel(objectName="month")
        self.status_label = QLabel(objectName="status")
        header.addWidget(self.month_label)
        header.addStretch()
        header.addWidget(self.status_label)

        budget_box = QVBoxLayout()
        budget_box.setSpacing(2)
        budget_title = QLabel("Orçamento:")
        self.budget_value = QLabel(objectName="budget_label")
        budget_box.addWidget(budget_title)
        budget_box.addWidget(self.budget_value)

        # Previsto section
        previsto_box = QVBoxLayout()
        previsto_box.setSpacing(2)
        self.planned_label = QLabel("Previsto")
        self.planned_value = QLabel(objectName="planned_value")
        self.planned_value.setProperty("class", "value")
        self.planned_bar = QProgressBar()
        self.planned_bar.setTextVisible(False)
        previsto_box.addWidget(self.planned_label)
        previsto_box.addWidget(self.planned_value)
        previsto_box.addWidget(self.planned_bar)

        # Realizado section
        realizado_box = QVBoxLayout()
        realizado_box.setSpacing(2)
        self.actual_label = QLabel("Realizado")
        self.actual_value = QLabel(objectName="actual_value")
        self.actual_value.setProperty("class", "value")
        self.actual_bar = QProgressBar()
        self.actual_bar.setTextVisible(False)
        realizado_box.addWidget(self.actual_label)
        realizado_box.addWidget(self.actual_value)
        realizado_box.addWidget(self.actual_bar)

        # Chips de resumo em duas linhas para evitar corte
        chips_grid = QGridLayout()
        chips_grid.setHorizontalSpacing(6)
        chips_grid.setVerticalSpacing(4)
        self.chip_previsto = QLabel(objectName="chip")
        self.chip_realizado = QLabel(objectName="chip")
        self.chip_eventos = QLabel(objectName="chip")
        self.chip_previsto.setWordWrap(True)
        self.chip_realizado.setWordWrap(True)
        self.chip_eventos.setWordWrap(True)

        chips_grid.addWidget(self.chip_previsto, 0, 0)
        chips_grid.addWidget(self.chip_realizado, 0, 1)
        chips_grid.addWidget(self.chip_eventos, 1, 0, 1, 2)

        card_layout.addLayout(header)
        card_layout.addLayout(budget_box)
        card_layout.addSpacing(4)
        card_layout.addLayout(previsto_box)
        card_layout.addSpacing(6)
        card_layout.addLayout(realizado_box)
        card_layout.addSpacing(6)
        card_layout.addLayout(chips_grid)

        root.addWidget(card_container)

    def set_data(self, data: MonthCardData) -> None:
        self._data = data
        self.month_label.setText(data.month_label)
        self.budget_value.setText(self._currency(data.budget))
        self.planned_value.setText(self._currency(data.planned))
        self.actual_value.setText(self._currency(data.actual))
        self._update_status()
        self._update_bars()

        events_txt = f"{data.events} evento(s)" if data.events else "sem eventos"
        self.chip_previsto.setText(f"Previsto: {self._currency(data.planned)}")
        self.chip_realizado.setText(f"Realizado: {self._currency(data.actual)}")
        self.chip_eventos.setText(events_txt)

    def _update_status(self) -> None:
        budget = self._data.budget
        planned = self._data.planned
        actual = self._data.actual

        if budget <= 0:
            text = "Sem orçamento"
            color = "#6b7280"
        elif actual > budget:
            text = "Estourado (realizado)"
            color = "#ef4444"
        elif planned > budget:
            text = "Estourado (previsto)"
            color = "#f59e0b"
        else:
            text = "Dentro do orçamento"
            color = "#10b981"

        bg = f"{color}20"  # alpha for pill background
        self.status_label.setText(text)
        self.status_label.setStyleSheet(
            f"background: {bg}; color: {color}; padding: 2px 8px; border-radius: 8px;"
        )
        self.chip_previsto.setStyleSheet("background: palette(alternate-base);")
        self.chip_realizado.setStyleSheet("background: palette(alternate-base);")
        self.chip_eventos.setStyleSheet("background: palette(alternate-base); color: palette(mid);")

    def _update_bars(self) -> None:
        budget = max(self._data.budget, 0.0)
        planned_pct = self._percentage(self._data.planned, budget)
        actual_pct = self._percentage(self._data.actual, budget)
        max_pct = max(100, planned_pct, actual_pct)

        self.planned_bar.setMaximum(int(max_pct))
        self.actual_bar.setMaximum(int(max_pct))
        self.planned_bar.setValue(int(planned_pct))
        self.actual_bar.setValue(int(actual_pct))

        accent = self._palette_color(QPalette.Highlight)
        warning = "#f59e0b"
        danger = "#ef4444"
        self.planned_bar.setStyleSheet(
            f"QProgressBar::chunk {{ background: {warning}; }}"
        )
        self.actual_bar.setStyleSheet(
            f"QProgressBar::chunk {{ background: {accent if actual_pct <= 100 else danger}; }}"
        )

    @staticmethod
    def _percentage(value: float, budget: float) -> float:
        if budget <= 0:
            return 0
        return max(0.0, (value / budget) * 100)

    @staticmethod
    def _currency(value: float) -> str:
        return f"R$ {value:,.2f}"

    def _palette_color(self, role: QPalette.ColorRole) -> str:
        return self.palette().color(role).name()
