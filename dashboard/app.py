from __future__ import annotations

import re
import sqlite3
import subprocess
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(layout="wide", page_title="HealthClaims ETL Dashboard")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "db/claims.db"
LOG_PATH = PROJECT_ROOT / "data/logs/pipeline.log"
BOOTSTRAP_FILE = PROJECT_ROOT / "data/raw/claims_sample.csv"


def ensure_db_bootstrapped() -> None:
    if DB_PATH.exists():
        return

    if not BOOTSTRAP_FILE.exists():
        st.error(
            "Database is missing and bootstrap file was not found at "
            f"`{BOOTSTRAP_FILE}`."
        )
        st.stop()

    with st.spinner("Database not found. Running ETL bootstrap on claims_sample.csv..."):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "etl.pipeline",
                "--file",
                str(BOOTSTRAP_FILE),
            ],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
        )

    if result.returncode != 0 or not DB_PATH.exists():
        error_output = (result.stderr or result.stdout).strip()
        st.error("Automatic ETL bootstrap failed. Dashboard cannot start.")
        if error_output:
            st.code(error_output)
        st.stop()


@st.cache_data(show_spinner=False)
def load_claims_data(db_path: Path) -> pd.DataFrame:
    if not db_path.exists():
        return pd.DataFrame()

    query = """
        SELECT
            claim_id,
            patient_id,
            provider_id,
            claim_date,
            service_date,
            billed_amount,
            paid_amount,
            processing_time_days,
            "claim_status (pending/approved/denied/processing)" AS claim_status
        FROM claims
    """
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(query, conn)

    df["claim_date"] = pd.to_datetime(df["claim_date"], errors="coerce")
    df["service_date"] = pd.to_datetime(df["service_date"], errors="coerce")
    df["processing_time_days"] = pd.to_numeric(df["processing_time_days"], errors="coerce")
    df["paid_amount"] = pd.to_numeric(df["paid_amount"], errors="coerce").fillna(0)
    df["billed_amount"] = pd.to_numeric(df["billed_amount"], errors="coerce").fillna(0)
    df["claim_status"] = df["claim_status"].fillna("unknown")
    return df


@st.cache_data(show_spinner=False)
def load_rejected_count(db_path: Path) -> int:
    if not db_path.exists():
        return 0
    with sqlite3.connect(db_path) as conn:
        result = conn.execute("SELECT COUNT(*) FROM rejected_claims").fetchone()
    return int(result[0]) if result else 0


def parse_pipeline_log(log_path: Path, max_rows: int = 10) -> pd.DataFrame:
    if not log_path.exists():
        return pd.DataFrame(columns=["timestamp", "status", "details"])

    lines = log_path.read_text(encoding="utf-8").splitlines()
    pattern = re.compile(r"^(?P<timestamp>[\d\-:\s]+)\s+\[(?P<status>[A-Z]+)\]\s+(?P<details>.*)$")

    records: list[dict[str, str]] = []
    for line in lines:
        match = pattern.match(line.strip())
        if not match:
            continue
        status = match.group("status")
        details = match.group("details")
        if status in {"SUCCESS", "ERROR"} or details.startswith("Starting pipeline"):
            records.append(
                {
                    "timestamp": match.group("timestamp"),
                    "status": status,
                    "details": details,
                }
            )

    if not records:
        return pd.DataFrame(columns=["timestamp", "status", "details"])

    return pd.DataFrame(records).tail(max_rows).iloc[::-1].reset_index(drop=True)


st.title("HealthClaims ETL Pipeline — Processing Dashboard")

ensure_db_bootstrapped()
claims_df = load_claims_data(DB_PATH)
rejected_total = load_rejected_count(DB_PATH)

if claims_df.empty:
    st.warning("No claims data found yet. Run the ETL pipeline to populate db/claims.db.")
    st.stop()

min_date = claims_df["claim_date"].min()
max_date = claims_df["claim_date"].max()

with st.sidebar:
    st.header("Filters")
    date_range = st.date_input(
        "Claim Date Range",
        value=(min_date.date(), max_date.date()),
        min_value=min_date.date(),
        max_value=max_date.date(),
    )

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = min_date.date()

filtered_df = claims_df[
    (claims_df["claim_date"].dt.date >= start_date)
    & (claims_df["claim_date"].dt.date <= end_date)
].copy()

total_claims = len(filtered_df)
total_paid = float(filtered_df["paid_amount"].sum())
sla_breach_rate = (
    (filtered_df["processing_time_days"] > 30).mean() * 100 if total_claims else 0.0
)
rejection_rate = (
    (rejected_total / (rejected_total + total_claims)) * 100
    if (rejected_total + total_claims) > 0
    else 0.0
)

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
metric_col1.metric("Total Claims", f"{total_claims:,}")
metric_col2.metric("Total Paid Amount", f"${total_paid:,.2f}")
metric_col3.metric("SLA Breach Rate %", f"{sla_breach_rate:.2f}%")
metric_col4.metric("Rejection Rate %", f"{rejection_rate:.2f}%")

left_col, right_col = st.columns([1.2, 1])

with left_col:
    st.subheader("Claim Volume by Status")
    status_order = ["approved", "denied", "pending", "processing"]
    status_counts = (
        filtered_df["claim_status"]
        .str.lower()
        .value_counts()
        .reindex(status_order, fill_value=0)
        .rename_axis("claim_status")
        .reset_index(name="claim_count")
    )
    st.bar_chart(status_counts, x="claim_status", y="claim_count", use_container_width=True)

with right_col:
    st.subheader("Top 10 SLA Breaches")
    sla_breaches = (
        filtered_df[filtered_df["processing_time_days"] > 30][
            ["claim_id", "patient_id", "provider_id", "processing_time_days", "claim_status", "claim_date"]
        ]
        .sort_values("processing_time_days", ascending=False)
        .head(10)
    )
    st.dataframe(sla_breaches, use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("Pipeline Run History")
history_df = parse_pipeline_log(LOG_PATH, max_rows=10)
if history_df.empty:
    st.info("No pipeline run history found yet in data/logs/pipeline.log.")
else:
    st.dataframe(history_df, use_container_width=True, hide_index=True)
