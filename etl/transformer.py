from __future__ import annotations

from datetime import datetime

import pandas as pd

REQUIRED_FIELDS = ["claim_id", "patient_id", "billed_amount"]


def transform_claims(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Validate and transform claims data.

    Returns:
        (clean_df, rejected_df)
    """
    working = df.copy()

    # Ensure required columns exist even if input schema drifts.
    for col in ["paid_amount", "processing_time_days", "claim_date", "service_date"]:
        if col not in working.columns:
            working[col] = pd.NA

    # Normalize numeric and date columns.
    working["billed_amount"] = pd.to_numeric(working["billed_amount"], errors="coerce")
    working["paid_amount"] = pd.to_numeric(working["paid_amount"], errors="coerce")
    working["processing_time_days"] = pd.to_numeric(working["processing_time_days"], errors="coerce")
    working["claim_date"] = pd.to_datetime(working["claim_date"], errors="coerce")
    working["service_date"] = pd.to_datetime(working["service_date"], errors="coerce")

    # Build rejection reason per row.
    reasons: list[str] = []
    for _, row in working.iterrows():
        row_reasons: list[str] = []

        missing_fields = [field for field in REQUIRED_FIELDS if pd.isna(row.get(field))]
        if missing_fields:
            row_reasons.append(f"missing required fields: {', '.join(missing_fields)}")

        billed_amount = row.get("billed_amount")
        paid_amount = row.get("paid_amount")

        if pd.isna(billed_amount) or billed_amount <= 0:
            row_reasons.append("invalid billed_amount (must be > 0)")

        if pd.notna(paid_amount) and pd.notna(billed_amount) and paid_amount > billed_amount:
            row_reasons.append("invalid paid_amount (must be <= billed_amount)")

        if pd.isna(row.get("claim_date")):
            row_reasons.append("invalid claim_date")
        if pd.isna(row.get("service_date")):
            row_reasons.append("invalid service_date")

        reasons.append("; ".join(row_reasons))

    working["rejection_reason"] = reasons
    rejected_mask = working["rejection_reason"] != ""

    rejected_df = working[rejected_mask].copy()
    clean_df = working[~rejected_mask].copy()
    clean_df = clean_df.drop(columns=["rejection_reason"], errors="ignore")

    # SLA breach flag required for downstream reporting.
    clean_df["sla_breach"] = clean_df["processing_time_days"].fillna(0) > 30
    clean_df["load_timestamp"] = datetime.now()
    rejected_df["load_timestamp"] = datetime.now()

    return clean_df, rejected_df
