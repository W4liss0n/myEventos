from typing import List

from PySide6.QtWidgets import QGridLayout, QLabel, QScrollArea, QVBoxLayout, QWidget

from .month_card import MonthCard, MonthCardData


class ReportsView(QWidget):
    """Visão de relatórios com cards mensais de exemplo."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._cards: List[MonthCard] = []
        self._grid: QGridLayout | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(12, 12, 12, 12)
        root_layout.setSpacing(12)

        title = QLabel("Resumo Anual (modelo)")
        title.setStyleSheet("font-size: 18px; font-weight: 700;")
        subtitle = QLabel(
            "Cards prontos para receber dados reais (orçamento, previsto e realizado)."
        )
        subtitle.setStyleSheet("color: palette(mid);")

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        self._grid = QGridLayout(scroll_content)
        self._grid.setSpacing(12)
        self._grid.setContentsMargins(0, 0, 0, 0)

        sample_data = self._sample_cards()
        columns = 2
        for idx, data in enumerate(sample_data):
            row = idx // columns
            col = idx % columns
            card = MonthCard(data)
            self._cards.append(card)
            self._grid.addWidget(card, row, col)

        scroll.setWidget(scroll_content)

        root_layout.addWidget(title)
        root_layout.addWidget(subtitle)
        root_layout.addWidget(scroll)

    @staticmethod
    def _sample_cards() -> List[MonthCardData]:
        return [
            MonthCardData("Jan", 20000, 15000, 14000, 6),
            MonthCardData("Fev", 20000, 22000, 18000, 8),
            MonthCardData("Mar", 22000, 21000, 23000, 7),
            MonthCardData("Abr", 22000, 17000, 16000, 5),
            MonthCardData("Mai", 24000, 26000, 25000, 10),
            MonthCardData("Jun", 24000, 18000, 17500, 4),
            MonthCardData("Jul", 24000, 19000, 18500, 4),
            MonthCardData("Ago", 26000, 24000, 21000, 9),
            MonthCardData("Set", 26000, 20000, 19000, 6),
            MonthCardData("Out", 26000, 27000, 26500, 11),
            MonthCardData("Nov", 26000, 25000, 25500, 7),
            MonthCardData("Dez", 26000, 23000, 23500, 8),
        ]

    def update_cards(self, data: List[MonthCardData]) -> None:
        """Permite atualizar a lista de cards com dados reais."""
        for card in self._cards:
            card.setParent(None)
        self._cards = []

        if self._grid is None:
            return

        # Limpa layout existente
        while self._grid.count():
            item = self._grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        columns = 2
        for idx, item_data in enumerate(data):
            row = idx // columns
            col = idx % columns
            card = MonthCard(item_data)
            self._cards.append(card)
            self._grid.addWidget(card, row, col)
