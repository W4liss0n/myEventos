from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import calendar
from typing import Dict, Iterable, List, Optional, Tuple

from sqlalchemy.orm import Session

from src.infrastructure.db import SessionLocal
from src.domain import models


# Meses em português para manter consistência com a UI
MONTH_LABELS = [
    "Janeiro",
    "Fevereiro",
    "Março",
    "Abril",
    "Maio",
    "Junho",
    "Julho",
    "Agosto",
    "Setembro",
    "Outubro",
    "Novembro",
    "Dezembro",
]

DEFAULT_CARGOS = {"Motorista": Decimal("0"), "Ajudante": Decimal("0")}


@contextmanager
def session_scope() -> Iterable[Session]:
    """Context manager para sessão SQLAlchemy com commit/rollback seguros."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


class CargoService:
    def ensure_defaults(self, defaults: Dict[str, Decimal] = DEFAULT_CARGOS) -> Dict[str, models.Cargo]:
        """Garante que cargos padrão existam e retorna um mapa nome -> Cargo."""
        created: Dict[str, models.Cargo] = {}
        with session_scope() as session:
            for nome, valor in defaults.items():
                cargo = session.query(models.Cargo).filter_by(nome=nome).one_or_none()
                if cargo is None:
                    cargo = models.Cargo(nome=nome, valor_unitario=valor)
                    session.add(cargo)
                else:
                    # Mantém o valor atual se já existir
                    pass
                created[nome] = cargo
        return created

    def upsert(self, nome: str, valor_unitario: Decimal) -> models.Cargo:
        with session_scope() as session:
            cargo = session.query(models.Cargo).filter_by(nome=nome).one_or_none()
            if cargo is None:
                cargo = models.Cargo(nome=nome, valor_unitario=valor_unitario)
                session.add(cargo)
            else:
                cargo.valor_unitario = valor_unitario
            session.flush()
            session.refresh(cargo)
            return cargo

    def get_by_name(self, nome: str) -> Optional[models.Cargo]:
        with session_scope() as session:
            return session.query(models.Cargo).filter_by(nome=nome).one_or_none()


class OrcamentoService:
    def __init__(self, cargo_service: Optional[CargoService] = None) -> None:
        self.cargo_service = cargo_service or CargoService()

    def _get_or_create_orcamento(self, session: Session, ano: int, mes: int) -> models.OrcamentoMensal:
        orc = session.query(models.OrcamentoMensal).filter_by(ano=ano, mes=mes).one_or_none()
        if orc is None:
            orc = models.OrcamentoMensal(ano=ano, mes=mes)
            session.add(orc)
            session.flush()
        return orc

    def set_finance_snapshot(
        self,
        year: int,
        valor_motorista: Decimal,
        valor_ajudante: Decimal,
        quantidades: Dict[str, List[int]],
    ) -> None:
        """Atualiza valores unitários e quantidades mensais (12 meses) para Motorista/Ajudante."""
        driver = self.cargo_service.upsert("Motorista", valor_motorista)
        helper = self.cargo_service.upsert("Ajudante", valor_ajudante)
        cargo_map = {"Motorista": driver, "Ajudante": helper}

        with session_scope() as session:
            for idx in range(12):
                mes = idx + 1
                orc = self._get_or_create_orcamento(session, year, mes)
                for cargo_nome, cargo in cargo_map.items():
                    if cargo_nome.lower().startswith("ajud"):
                        qtds = quantidades.get("ajudantes") or quantidades.get("ajudante") or []
                    else:
                        qtds = quantidades.get("motoristas") or quantidades.get("motorista") or []
                    quantidade = qtds[idx] if idx < len(qtds) else 0
                    registro = (
                        session.query(models.OrcamentoMensalCargo)
                        .filter_by(orcamento_mensal_id=orc.id, cargo_id=cargo.id)
                        .one_or_none()
                    )
                    if registro is None:
                        registro = models.OrcamentoMensalCargo(
                            orcamento=orc,
                            cargo=cargo,
                            quantidade_planejada=quantidade,
                            valor_unitario=cargo.valor_unitario,
                        )
                        registro.recalc_total()
                        session.add(registro)
                    else:
                        registro.quantidade_planejada = quantidade
                        registro.valor_unitario = cargo.valor_unitario
                        registro.recalc_total()
            session.flush()

    def get_finance_snapshot(self, year: int) -> dict:
        """Retorna estrutura usada pela FinanceView."""
        self.cargo_service.ensure_defaults()
        with session_scope() as session:
            cargos = {c.nome: c for c in session.query(models.Cargo).all()}
            data = {
                "valor_motorista": float(cargos.get("Motorista", models.Cargo(nome="", valor_unitario=0)).valor_unitario),
                "valor_ajudante": float(cargos.get("Ajudante", models.Cargo(nome="", valor_unitario=0)).valor_unitario),
                "quantidades": {"ajudantes": [0] * 12, "motoristas": [0] * 12},
                "totais_mes": [0.0] * 12,
            }

            registros = (
                session.query(models.OrcamentoMensal)
                .filter_by(ano=year)
                .options()
                .all()
            )
            orc_map = {(o.mes): o for o in registros}

            for mes in range(1, 13):
                orc = orc_map.get(mes)
                if not orc:
                    continue
                total_mes = Decimal("0")
                for item in orc.cargos:
                    nome = item.cargo.nome if item.cargo else ""
                    if nome.lower().startswith("ajud"):
                        data["quantidades"]["ajudantes"][mes - 1] = int(item.quantidade_planejada)
                    elif nome.lower().startswith("motor"):
                        data["quantidades"]["motoristas"][mes - 1] = int(item.quantidade_planejada)
                    total_mes += item.valor_total_planejado
                data["totais_mes"][mes - 1] = float(total_mes)

            return data

    def total_orcamento_mes(self, year: int, month: int) -> Decimal:
        with session_scope() as session:
            orc = (
                session.query(models.OrcamentoMensal)
                .filter_by(ano=year, mes=month)
                .one_or_none()
            )
            if not orc:
                return Decimal("0")
            return orc.total_planejado()


class EventoService:
    def __init__(self) -> None:
        pass

    def create_event(
        self,
        year: int,
        month: int,
        day: int,
        *,
        titulo: str,
        responsavel: str,
        status: str,
        valor_previsto: Decimal,
        hora: Optional[str] = None,
        valor_concreto: Optional[Decimal] = None,
    ) -> models.Evento:
        with session_scope() as session:
            dt = date(year, month, day)
            evt = models.Evento(
                data=dt,
                descricao=titulo,
                hora=hora,
                responsavel=responsavel,
                status=status,
                valor_previsto=valor_previsto,
                valor_concreto=valor_concreto,
            )
            session.add(evt)
            session.flush()
            session.refresh(evt)
            return evt

    def update_event(
        self,
        event_id: int,
        *,
        status: Optional[str] = None,
        valor_concreto: Optional[Decimal] = None,
    ) -> Optional[models.Evento]:
        with session_scope() as session:
            evt = session.get(models.Evento, event_id)
            if evt is None:
                return None
            if status is not None:
                evt.status = status
            if valor_concreto is not None:
                evt.valor_concreto = valor_concreto
            session.flush()
            session.refresh(evt)
            return evt

    def list_by_month(self, year: int, month: int) -> List[models.Evento]:
        with session_scope() as session:
            return (
                session.query(models.Evento)
                .filter_by(ano_ref=year, mes_ref=month)
                .order_by(models.Evento.data.asc())
                .all()
            )

    def summaries_by_month(self, year: int) -> List[dict]:
        """Retorna lista de 12 meses com planned, actual e events (ignora cancelados)."""
        summaries: List[dict] = []
        with session_scope() as session:
            for month in range(1, 13):
                events = (
                    session.query(models.Evento)
                    .filter_by(ano_ref=year, mes_ref=month)
                    .all()
                )
                planned = Decimal("0")
                actual = Decimal("0")
                count = 0
                for ev in events:
                    if self._is_cancelled(ev.status):
                        continue
                    planned += ev.valor_previsto or Decimal("0")
                    if ev.valor_concreto is not None:
                        actual += ev.valor_concreto
                    count += 1
                summaries.append(
                    {"month": MONTH_LABELS[month - 1], "planned": float(planned), "actual": float(actual), "events": count}
                )
        return summaries

    @staticmethod
    def _is_cancelled(status: str) -> bool:
        return "cancel" in (status or "").lower()


def weekday_label_for(year: int, month: int, day: int) -> str:
    """Retorna label em PT-BR abreviado (Seg, Ter...) para o dia informado."""
    wk = date(year, month, day).weekday()  # 0=Seg
    labels = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    return labels[wk]


def month_range(year: int, month: int) -> Tuple[int, int]:
    """Retorna (first_weekday_idx, total_days) compatível com calendar.monthrange (0=Seg)."""
    return calendar.monthrange(year, month)
