from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def extract_claims(file_path: str | Path) -> pd.DataFrame:
    """
    Read a raw claims CSV file and return a DataFrame.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Raw file not found: {path}")

    df = pd.read_csv(path)
    logger.info("Extracted %s rows from %s", len(df), path)
    return df
