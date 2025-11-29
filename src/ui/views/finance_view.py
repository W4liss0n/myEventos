from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import List

from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QFormLayout,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QHBoxLayout,
    QDoubleSpinBox,
)

from src.application.services import OrcamentoService


class FinanceView(QWidget):
    """Tela de financeiro: valores de cargos e quantidades previstas por mês."""

    budgets_changed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.months: List[str] = [
            "Jan",
            "Fev",
            "Mar",
            "Abr",
            "Mai",
            "Jun",
            "Jul",
            "Ago",
            "Set",
            "Out",
            "Nov",
            "Dez",
        ]
        self._loading = False
        self.year = date.today().year
        self._orcamento_service = OrcamentoService()
        self._build_ui()
        self._wire_events()
        self._load_data()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        title = QLabel("Financeiro · Valores e quantidades previstas")
        title.setStyleSheet("font-size: 18px; font-weight: 700;")
        subtitle = QLabel("Defina o valor unitário de Motorista/Ajudante e a quantidade de cada um por mês.")
        subtitle.setStyleSheet("color: palette(mid);")

        form = QFormLayout()
        form.setSpacing(8)
        form.setLabelAlignment(Qt.AlignLeft)
        self.driver_value = self._build_money_input()
        self.helper_value = self._build_money_input()
        form.addRow("Motorista (R$)", self.driver_value)
        form.addRow("Ajudante (R$)", self.helper_value)

        grid_row = QHBoxLayout()
        grid_row.setContentsMargins(0, 0, 0, 0)
        grid_row.setSpacing(0)
        self.table = self._build_table()
        grid_row.addWidget(self.table)

        root.addWidget(title)
        root.addWidget(subtitle)
        root.addLayout(form)
        root.addLayout(grid_row)
        root.addStretch()

    def _wire_events(self) -> None:
        self.driver_value.valueChanged.connect(self._on_data_changed)
        self.helper_value.valueChanged.connect(self._on_data_changed)
        self.table.itemChanged.connect(lambda _item: self._on_data_changed())

    def _build_money_input(self) -> QDoubleSpinBox:
        spin = QDoubleSpinBox()
        spin.setRange(0, 1_000_000)
        spin.setDecimals(2)
        spin.setSingleStep(10.0)
        spin.setPrefix("R$ ")
        spin.setAlignment(Qt.AlignRight)
        spin.setButtonSymbols(QDoubleSpinBox.PlusMinus)
        spin.setSizePolicy(spin.sizePolicy().horizontalPolicy(), spin.sizePolicy().verticalPolicy())
        return spin

    def _build_table(self) -> QTableWidget:
        table = QTableWidget(2, len(self.months))
        table.setHorizontalHeaderLabels(self.months)
        table.setVerticalHeaderLabels(["Ajudantes", "Motoristas"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        table.setAlternatingRowColors(True)
        table.setStyleSheet("QTableWidget { gridline-color: palette(mid); }")
        table.setEditTriggers(QTableWidget.AllEditTriggers)

        for row in range(2):
            for col in range(len(self.months)):
                item = QTableWidgetItem("0")
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(item.flags() | Qt.ItemIsEditable)
                table.setItem(row, col, item)
        return table

    def _load_data(self) -> None:
        """Carrega valores do SQLite para a UI."""
        self._loading = True
        snapshot = self._orcamento_service.get_finance_snapshot(self.year)
        self.driver_value.setValue(snapshot.get("valor_motorista", 0.0))
        self.helper_value.setValue(snapshot.get("valor_ajudante", 0.0))

        for idx, val in enumerate(snapshot.get("quantidades", {}).get("ajudantes", [])):
            self._set_int_cell(0, idx, val)
        for idx, val in enumerate(snapshot.get("quantidades", {}).get("motoristas", [])):
            self._set_int_cell(1, idx, val)
        self._loading = False
        self._emit_budget_change()

    def get_values(self) -> dict:
        """Retorna um dicionário simples com valores unitários e quantidades por mês."""
        data: dict = {
            "valor_motorista": self.driver_value.value(),
            "valor_ajudante": self.helper_value.value(),
            "quantidades": {
                "ajudantes": [],
                "motoristas": [],
            },
            "totais_mes": [],
        }

        for col in range(len(self.months)):
            ajud_val = self._read_int_cell(0, col)
            mot_val = self._read_int_cell(1, col)
            data["quantidades"]["ajudantes"].append(ajud_val)
            data["quantidades"]["motoristas"].append(mot_val)
            total_mes = ajud_val * data["valor_ajudante"] + mot_val * data["valor_motorista"]
            data["totais_mes"].append(total_mes)
        return data

    def _read_int_cell(self, row: int, col: int) -> int:
        item = self.table.item(row, col)
        if item is None:
            return 0
        try:
            return max(0, int(item.text()))
        except ValueError:
            return 0

    def _set_int_cell(self, row: int, col: int, value: int) -> None:
        item = self.table.item(row, col)
        if item is None:
            item = QTableWidgetItem(str(value))
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, col, item)
        else:
            item.setText(str(int(value)))

    def _on_data_changed(self) -> None:
        if self._loading:
            return
        self._persist_finance_values()
        self._emit_budget_change()

    def _persist_finance_values(self) -> None:
        data = self.get_values()
        quantidades = {
            "ajudantes": data["quantidades"]["ajudantes"],
            "motoristas": data["quantidades"]["motoristas"],
        }
        self._orcamento_service.set_finance_snapshot(
            self.year,
            Decimal(str(data["valor_motorista"])),
            Decimal(str(data["valor_ajudante"])),
            quantidades,
        )

    def _emit_budget_change(self) -> None:
        self.budgets_changed.emit()
