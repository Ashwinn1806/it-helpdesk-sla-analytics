"""SLA and datetime metric calculations for IT help-desk tickets."""

import numpy as np
import pandas as pd

from src.config import (
    REFERENCE_TIMESTAMP,
    RESOLVED_STATUSES,
    RESPONSE_SLA_TARGETS_HOURS,
    SLA_TARGETS_HOURS,
)


def calculate_calendar_hours(start_ts: pd.Timestamp, end_ts: pd.Timestamp) -> float | None:
    """Return elapsed calendar hours between two timestamps, or None if missing."""
    if pd.isna(start_ts) or pd.isna(end_ts):
        return None
    hours = (end_ts - start_ts).total_seconds() / 3600.0
    return round(float(hours), 2)


def classify_aging_bucket(age_hours: float | None, is_resolved: int) -> str:
    """Bucket unresolved tickets by age; resolved tickets return 'Resolved'."""
    if is_resolved == 1 or age_hours is None or pd.isna(age_hours):
        return "Resolved"
    if age_hours <= 24.0:
        return "0-24 Hours"
    if age_hours <= 72.0:
        return "24-72 Hours"
    if age_hours <= 168.0:
        return "3-7 Days"
    return "> 7 Days"


def apply_sla_calculations(
    df: pd.DataFrame,
    reference_ts: pd.Timestamp | object = REFERENCE_TIMESTAMP,
) -> pd.DataFrame:
    """Compute calendar-hour resolution time, ticket aging, and SLA status flags."""
    result = df.copy()
    ref_ts = pd.Timestamp(reference_ts)

    result["sla_target_hours"] = result["priority"].map(SLA_TARGETS_HOURS)
    result["response_sla_target_hours"] = result["priority"].map(RESPONSE_SLA_TARGETS_HOURS)

    # First-response time (only when timestamp exists and is >= created_timestamp)
    resp_diff = (result["first_response_timestamp"] - result["created_timestamp"]).dt.total_seconds() / 3600.0
    result["first_response_hours"] = np.where(resp_diff >= 0, np.round(resp_diff, 2), np.nan)

    # A ticket is genuinely resolved only if status is Closed/Resolved AND resolved_timestamp >= created_timestamp
    has_valid_resolved_ts = result["resolved_timestamp"].notna() & (
        result["resolved_timestamp"] >= result["created_timestamp"]
    )
    is_closed_status = result["ticket_status"].isin(RESOLVED_STATUSES)
    result["is_resolved"] = np.where(is_closed_status & has_valid_resolved_ts, 1, 0)

    # Resolution time in calendar hours (strictly NULL for unresolved tickets)
    res_diff = (result["resolved_timestamp"] - result["created_timestamp"]).dt.total_seconds() / 3600.0
    result["resolution_time_hours"] = np.where(
        result["is_resolved"] == 1,
        np.round(res_diff, 2),
        np.nan,
    )

    # Ticket age in calendar hours (calculated separately for unresolved tickets only)
    age_diff = (ref_ts - result["created_timestamp"]).dt.total_seconds() / 3600.0
    result["ticket_age_hours"] = np.where(
        result["is_resolved"] == 0,
        np.round(np.maximum(age_diff, 0.0), 2),
        np.nan,
    )

    # SLA status classification
    conditions = [
        (result["is_resolved"] == 1) & (result["resolution_time_hours"] <= result["sla_target_hours"]),
        (result["is_resolved"] == 1) & (result["resolution_time_hours"] > result["sla_target_hours"]),
        (result["is_resolved"] == 0) & (result["ticket_age_hours"] > result["sla_target_hours"]),
        (result["is_resolved"] == 0) & (result["ticket_age_hours"] <= result["sla_target_hours"]),
    ]
    choices = ["Met", "Breached", "Open - Overdue", "Open - Within SLA"]
    result["sla_status"] = np.select(conditions, choices, default="Unknown")

    # Binary SLA indicators (populated only for resolved tickets so averages exclude open tickets)
    result["is_sla_met"] = np.where(
        result["is_resolved"] == 1,
        np.where(result["sla_status"] == "Met", 1.0, 0.0),
        np.nan,
    )
    result["is_sla_breached"] = np.where(
        result["is_resolved"] == 1,
        np.where(result["sla_status"] == "Breached", 1.0, 0.0),
        np.nan,
    )

    result["aging_bucket"] = [
        classify_aging_bucket(age, res)
        for age, res in zip(result["ticket_age_hours"], result["is_resolved"])
    ]

    result["is_weekend"] = np.where(result["created_timestamp"].dt.day_of_week >= 5, 1, 0)
    result["is_reopened"] = np.where(result["reopen_count"] > 0, 1, 0)

    return result
