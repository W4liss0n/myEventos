from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, scoped_session, sessionmaker

# Caminho do banco local (offline)
DB_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DB_DIR / "my_eventos.db"
DB_DIR.mkdir(parents=True, exist_ok=True)

# Engine e fábrica de sessões
engine = create_engine(f"sqlite:///{DB_PATH}", future=True, echo=False)
SessionLocal = scoped_session(
    sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
)


class Base(DeclarativeBase):
    """Base declarativa compartilhada pelos modelos SQLAlchemy."""

    pass


def init_db() -> None:
    """Cria as tabelas se não existirem."""
    # Import tardio para registrar os modelos
    from src.domain import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
