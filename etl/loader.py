from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

DB_PATH = Path("db/claims.db")
SCHEMA_PATH = Path("db/schema.sql")


def init_db(db_path: str | Path = DB_PATH, schema_path: str | Path = SCHEMA_PATH) -> Path:
    """
    Create SQLite DB and apply schema.
    """
    db_path = Path(db_path)
    schema_path = Path(schema_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")

    schema_sql = schema_path.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)
        conn.commit()

    logger.info("Initialized database at %s", db_path)
    return db_path


def load_claims(clean_df: pd.DataFrame, rejected_df: pd.DataFrame, db_path: str | Path = DB_PATH) -> None:
    """
    Load clean and rejected claims into SQLite tables.
    """
    db_path = Path(db_path)
    with sqlite3.connect(db_path) as conn:
        clean_df.to_sql("claims", conn, if_exists="append", index=False)
        rejected_df.to_sql("rejected_claims", conn, if_exists="append", index=False)
        conn.commit()

    logger.info("Loaded %s clean rows into claims", len(clean_df))
    logger.info("Loaded %s rejected rows into rejected_claims", len(rejected_df))
