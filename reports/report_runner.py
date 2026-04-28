from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

DB_PATH = Path("db/claims.db")

QUERIES: dict[str, str] = {
    "sla_breach_report": """
        SELECT
            payer_id,
            COUNT(*) AS sla_breach_count
        FROM claims
        WHERE processing_time_days > 30
        GROUP BY payer_id
        ORDER BY sla_breach_count DESC, payer_id;
    """,
    "claim_status_summary": """
        SELECT
            "claim_status (pending/approved/denied/processing)" AS claim_status,
            COUNT(*) AS claim_count,
            ROUND(SUM(COALESCE(paid_amount, 0)), 2) AS total_paid_amount
        FROM claims
        GROUP BY "claim_status (pending/approved/denied/processing)"
        ORDER BY claim_count DESC, claim_status;
    """,
    "provider_performance": """
        SELECT
            provider_id,
            ROUND(AVG(processing_time_days), 2) AS avg_processing_time_days
        FROM claims
        GROUP BY provider_id
        ORDER BY avg_processing_time_days DESC, provider_id;
    """,
    "daily_processing_volume": """
        SELECT
            DATE(claim_date) AS claim_day,
            COUNT(*) AS claim_count
        FROM claims
        WHERE DATE(claim_date) >= DATE('now', '-30 day')
        GROUP BY DATE(claim_date)
        ORDER BY claim_day;
    """,
    "anomaly_detection": """
        SELECT
            claim_id,
            patient_id,
            provider_id,
            billed_amount,
            paid_amount,
            payer_id
        FROM claims
        WHERE paid_amount > billed_amount
        ORDER BY claim_id;
    """,
    "denial_rate_by_payer": """
        SELECT
            payer_id,
            COUNT(*) AS total_claims,
            SUM(CASE WHEN LOWER("claim_status (pending/approved/denied/processing)") = 'denied' THEN 1 ELSE 0 END) AS denied_claims,
            ROUND(
                100.0 * SUM(CASE WHEN LOWER("claim_status (pending/approved/denied/processing)") = 'denied' THEN 1 ELSE 0 END)
                / NULLIF(COUNT(*), 0),
                2
            ) AS denial_rate_pct
        FROM claims
        GROUP BY payer_id
        ORDER BY denial_rate_pct DESC, payer_id;
    """,
}


def format_results(headers: list[str], rows: list[tuple]) -> str:
    if not rows:
        return "(no rows)"

    widths = [len(h) for h in headers]
    for row in rows:
        for idx, value in enumerate(row):
            widths[idx] = max(widths[idx], len(str(value)))

    header_line = " | ".join(h.ljust(widths[idx]) for idx, h in enumerate(headers))
    separator = "-+-".join("-" * widths[idx] for idx in range(len(headers)))
    data_lines = [
        " | ".join(str(value).ljust(widths[idx]) for idx, value in enumerate(row))
        for row in rows
    ]
    return "\n".join([header_line, separator, *data_lines])


def run_query(conn: sqlite3.Connection, query_name: str) -> None:
    sql = QUERIES[query_name]
    cursor = conn.execute(sql)
    rows = cursor.fetchall()
    headers = [col[0] for col in cursor.description]

    print(f"\n=== {query_name} ===")
    print(format_results(headers, rows))
    print(f"rows: {len(rows)}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run claims SQL reports")
    parser.add_argument(
        "--query",
        choices=sorted(QUERIES.keys()),
        help="Run a specific query by name. If omitted, all queries run.",
    )
    parser.add_argument(
        "--db",
        default=str(DB_PATH),
        help="Path to SQLite database (default: db/claims.db)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    db_path = Path(args.db)

    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")

    with sqlite3.connect(db_path) as conn:
        if args.query:
            run_query(conn, args.query)
        else:
            for query_name in QUERIES:
                run_query(conn, query_name)


if __name__ == "__main__":
    main()
