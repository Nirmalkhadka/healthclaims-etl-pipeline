from __future__ import annotations

import argparse
import logging

from etl.extractor import extract_claims
from etl.loader import init_db, load_claims
from etl.transformer import transform_claims


def run(file_path: str) -> None:
    raw_df = extract_claims(file_path)
    clean_df, rejected_df = transform_claims(raw_df)
    db_path = init_db()
    load_claims(clean_df, rejected_df, db_path=db_path)

    logging.info(
        "Pipeline complete for %s: loaded=%s rejected=%s",
        file_path,
        len(clean_df),
        len(rejected_df),
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Healthcare claims ETL pipeline")
    parser.add_argument(
        "--file",
        required=True,
        help="Path to raw claims CSV, e.g. data/raw/claims_sample.csv",
    )
    return parser.parse_args()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s - %(message)s")
    args = parse_args()
    run(args.file)
