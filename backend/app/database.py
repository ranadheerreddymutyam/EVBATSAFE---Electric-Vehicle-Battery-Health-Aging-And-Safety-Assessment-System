"""
Database session and engine management using SQLAlchemy 2.0.
Configured for SQLite by default, fully migratable to PostgreSQL.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from .config import settings

connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False,
    future=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()

def get_db():
    """Dependency injection generator for database sessions."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
