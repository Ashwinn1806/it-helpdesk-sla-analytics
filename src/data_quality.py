"""Data quality profiling, anomaly detection, and summary reporting."""

import pandas as pd

from src.config import DQ_SUMMARY_FILE, QUARANTINE_FILE, RESOLVED_STATUSES


def _is_blank_series(series: pd.Series) -> pd.Series:
    return series.isna() | (series.astype(str).str.strip() == "") | (series.astype(str).str.strip().str.lower() == "nan")


def profile_and_quarantine(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Audit raw ticket records for data quality issues.

    Returns:
        valid_df: Deduplicated records with valid timestamps and non-negative intervals.
        quarantine_df: Excluded records with explicit `quarantine_reason`.
        dq_summary_df: Aggregated issue counts for reporting and Power BI Page 4.
    """
    df = raw_df.copy()
    total_raw = len(df)

    # Parse timestamps coercively to detect malformed date strings
    created_parsed = pd.to_datetime(df["created_timestamp"], errors="coerce")
    first_resp_parsed = pd.to_datetime(df["first_response_timestamp"], errors="coerce")
    resolved_raw_blank = _is_blank_series(df["resolved_timestamp"])
    resolved_parsed = pd.to_datetime(df["resolved_timestamp"], errors="coerce")

    dup_mask = df.duplicated(subset=["ticket_id"], keep="first")
    invalid_created_mask = created_parsed.isna()
    invalid_resolved_mask = (~resolved_raw_blank) & resolved_parsed.isna()
    negative_res_mask = created_parsed.notna() & resolved_parsed.notna() & (resolved_parsed < created_parsed)
    negative_resp_mask = created_parsed.notna() & first_resp_parsed.notna() & (first_resp_parsed < created_parsed)
    negative_interval_mask = negative_res_mask | negative_resp_mask

    missing_category_mask = _is_blank_series(df["category"])
    missing_priority_mask = _is_blank_series(df["priority"])
    missing_res_on_closed_mask = df["ticket_status"].isin(RESOLVED_STATUSES) & resolved_raw_blank

    # Assign quarantine reasons (priority order so each excluded row has a clear root cause)
    quarantine_reasons = pd.Series("", index=df.index, dtype="object")
    quarantine_reasons = quarantine_reasons.where(~dup_mask, "Duplicate ticket_id")
    quarantine_reasons = quarantine_reasons.where(
        ~(quarantine_reasons == "") | ~invalid_created_mask, "Invalid created_timestamp"
    )
    quarantine_reasons = quarantine_reasons.where(
        ~(quarantine_reasons == "") | ~invalid_resolved_mask, "Invalid resolved_timestamp"
    )
    quarantine_reasons = quarantine_reasons.where(
        ~(quarantine_reasons == "") | ~negative_interval_mask, "Negative time interval"
    )

    quarantine_mask = quarantine_reasons != ""
    quarantine_df = df.loc[quarantine_mask].copy()
    quarantine_df["quarantine_reason"] = quarantine_reasons.loc[quarantine_mask]

    valid_df = df.loc[~quarantine_mask].copy()
    valid_df["was_category_missing"] = missing_category_mask.loc[~quarantine_mask].astype(int)
    valid_df["was_priority_missing"] = missing_priority_mask.loc[~quarantine_mask].astype(int)
    valid_df["missing_resolved_ts_flag"] = missing_res_on_closed_mask.loc[~quarantine_mask].astype(int)

    reopened_count = int((pd.to_numeric(valid_df["reopen_count"], errors="coerce").fillna(0) > 0).sum())
    unresolved_count = int(
        (
            ~valid_df["ticket_status"].isin(RESOLVED_STATUSES)
            | _is_blank_series(valid_df["resolved_timestamp"])
        ).sum()
    )

    summary_rows = [
        ("Duplicate Tickets", "Completeness & Uniqueness", int(dup_mask.sum()), "Quarantined (kept first occurrence)", "High"),
        ("Invalid Created Timestamps", "Validity", int(invalid_created_mask.sum()), "Quarantined from SLA calculations", "High"),
        ("Invalid Resolved Timestamps", "Validity", int(invalid_resolved_mask.sum()), "Quarantined from SLA calculations", "High"),
        ("Negative Time Intervals", "Consistency", int(negative_interval_mask.sum()), "Quarantined to protect average MTTR", "High"),
        ("Missing Categories", "Completeness", int(missing_category_mask.sum()), "Imputed as 'Uncategorized' and flagged", "Medium"),
        ("Missing Priorities", "Completeness", int(missing_priority_mask.sum()), "Defaulted to 'P3 - Medium' and flagged", "Medium"),
        ("Missing Resolution TS (Closed/Resolved)", "Consistency", int(missing_res_on_closed_mask.sum()), "Treated as unresolved (NULL resolution time)", "Medium"),
        ("Reopened Tickets", "Operational Quality", reopened_count, "Retained using final resolution timestamp", "Info"),
        ("Unresolved / Open Tickets", "Operational State", unresolved_count, "Excluded from MTTR; tracked via ticket age", "Info"),
    ]

    dq_summary_df = pd.DataFrame(
        summary_rows,
        columns=["metric_name", "issue_category", "record_count", "handling_action", "severity"],
    )
    dq_summary_df["total_raw_records"] = total_raw
    dq_summary_df["pct_of_raw"] = (dq_summary_df["record_count"] / max(total_raw, 1) * 100.0).round(2)

    return valid_df, quarantine_df, dq_summary_df


def save_quality_outputs(quarantine_df: pd.DataFrame, dq_summary_df: pd.DataFrame) -> None:
    """Persist quarantine records and aggregated quality summary CSVs."""
    QUARANTINE_FILE.parent.mkdir(parents=True, exist_ok=True)
    quarantine_df.to_csv(QUARANTINE_FILE, index=False)
    dq_summary_df.to_csv(DQ_SUMMARY_FILE, index=False)
