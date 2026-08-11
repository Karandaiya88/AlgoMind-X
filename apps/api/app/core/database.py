"""
Database connection layer — SQLAlchemy engine + session factory.

This is the first file in the codebase that actually connects to
PostgreSQL. Before this (Phases 1-9), DATABASE_URL was defined in
config.py but never used — every algorithm/benchmark/report endpoint was
stateless. Phase 10 (Auth/Dashboard/Analytics) is what actually needs
persistence, starting with the users table.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base class for all ORM models. Alembic's env.py imports this
    (via app.models) to autogenerate migrations from model metadata."""
    pass


def get_db():
    """FastAPI dependency — yields a DB session, always closed after
    the request, even if an exception occurs mid-request."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
