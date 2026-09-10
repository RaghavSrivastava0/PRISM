import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import DATABASE_URL, BASE_DIR

logger = logging.getLogger(__name__)

db_url = DATABASE_URL
connect_args = {}

if db_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
elif db_url.startswith("postgresql"):
    connect_args = {"connect_timeout": 2}

try:
    engine = create_engine(db_url, connect_args=connect_args)
    if db_url.startswith("postgresql"):
        # Quick check if database is reachable
        with engine.connect() as conn:
            pass
    logger.info(f"Connected to database: {db_url}")
except Exception as e:
    logger.warning(f"Failed to connect to {db_url}: {e}. Falling back to SQLite for local execution.")
    sqlite_path = (BASE_DIR / "prism_dev.db").resolve()
    db_url = f"sqlite:///{sqlite_path.as_posix()}"
    engine = create_engine(db_url, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
