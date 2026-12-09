"""Database engine, session management, and startup initialization (PostgreSQL/PostGIS + SQLite fallback)."""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from backend.app.config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Base SQLAlchemy declarative class."""


def get_db() -> Generator[Session, None, None]:
    """Yield a transactional SQLAlchemy session per FastAPI request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all ORM tables if they do not exist."""
    from backend.app.models import db_models  # noqa: F401

    Base.metadata.create_all(bind=engine)
