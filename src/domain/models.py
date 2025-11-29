from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from src.infrastructure.db import Base


class Cargo(Base):
    __tablename__ = "cargos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    valor_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"Cargo(id={self.id!r}, nome={self.nome!r}, valor_unitario={self.valor_unitario!r})"


class OrcamentoMensal(Base):
    __tablename__ = "orcamentos_mensais"
    __table_args__ = (UniqueConstraint("ano", "mes", name="uq_orcamento_periodo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ano: Mapped[int] = mapped_column(Integer, nullable=False)
    mes: Mapped[int] = mapped_column(Integer, nullable=False)

    cargos: Mapped[List["OrcamentoMensalCargo"]] = relationship(
        back_populates="orcamento", cascade="all, delete-orphan"
    )

    def total_planejado(self) -> Decimal:
        return sum((item.valor_total_planejado for item in self.cargos), start=Decimal("0"))

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"OrcamentoMensal(id={self.id!r}, ano={self.ano!r}, mes={self.mes!r})"


class OrcamentoMensalCargo(Base):
    __tablename__ = "orcamentos_mensais_cargos"
    __table_args__ = (UniqueConstraint("orcamento_mensal_id", "cargo_id", name="uq_orcamento_cargo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    orcamento_mensal_id: Mapped[int] = mapped_column(ForeignKey("orcamentos_mensais.id"), nullable=False)
    cargo_id: Mapped[int] = mapped_column(ForeignKey("cargos.id"), nullable=False)
    quantidade_planejada: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    valor_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    valor_total_planejado: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)

    orcamento: Mapped[OrcamentoMensal] = relationship(back_populates="cargos")
    cargo: Mapped[Cargo] = relationship()

    @validates("quantidade_planejada")
    def _validate_quantidade(self, _key: str, value: int) -> int:
        return max(0, value or 0)

    def recalc_total(self) -> None:
        self.valor_total_planejado = Decimal(self.quantidade_planejada or 0) * (self.valor_unitario or 0)

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return (
            f"OrcamentoMensalCargo(id={self.id!r}, cargo_id={self.cargo_id!r}, "
            f"quantidade_planejada={self.quantidade_planejada!r}, valor_unitario={self.valor_unitario!r})"
        )


class Evento(Base):
    __tablename__ = "eventos"
    __table_args__ = (
        Index("ix_evento_periodo", "ano_ref", "mes_ref"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[date] = mapped_column(Date, nullable=False)
    ano_ref: Mapped[int] = mapped_column(Integer, nullable=False)
    mes_ref: Mapped[int] = mapped_column(Integer, nullable=False)
    descricao: Mapped[str] = mapped_column(String(200), nullable=False)
    hora: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    responsavel: Mapped[str] = mapped_column(String(120), nullable=False)
    valor_previsto: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    valor_concreto: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="planejado")
    observacoes: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    data_pagamento: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    observacoes_financeiras: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    @validates("valor_previsto", "valor_concreto")
    def _validate_valores(self, _key: str, value: Decimal | None) -> Decimal | None:
        if value is None:
            return None
        return max(Decimal("0"), Decimal(value))

    @validates("data")
    def _validate_data(self, _key: str, value: date) -> date:
        self.ano_ref = value.year
        self.mes_ref = value.month
        return value

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"Evento(id={self.id!r}, data={self.data!r}, descricao={self.descricao!r}, status={self.status!r})"
