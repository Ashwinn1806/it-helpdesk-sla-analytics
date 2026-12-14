"""Unit tests for raw data generation, deduplication, and cleaning rules."""

import pandas as pd

from src.clean_transform import clean_and_transform, standardize_category, standardize_priority
from src.generate_data import generate_raw_tickets


def test_standardize_priority_handles_messy_and_missing():
    assert standardize_priority("p1") == "P1 - Critical"
    assert standardize_priority("HIGH") == "P2 - High"
    assert standardize_priority("medium") == "P3 - Medium"
    assert standardize_priority("p4 - low") == "P4 - Low"
    assert standardize_priority(None) == "P3 - Medium"
    assert standardize_priority("  ") == "P3 - Medium"


def test_standardize_category_handles_whitespace_and_missing():
    assert standardize_category("  hardware ") == "Hardware"
    assert standardize_category("access management") == "Access Management"
    assert standardize_category(None) == "Uncategorized"
    assert standardize_category("") == "Uncategorized"


def test_clean_and_transform_quarantines_bad_rows_and_preserves_5000_plus():
    raw_df = generate_raw_tickets(n_unique=5250, n_duplicates=120, seed=42)
    assert len(raw_df) == 5370

    fact_df, dims, quarantine_df, dq_summary = clean_and_transform(raw_df)

    # At least 5,000 clean unique tickets remain after quarantining defects
    assert len(fact_df) >= 5000
    assert fact_df["ticket_id"].is_unique

    # Verify quarantined reasons exist for duplicates, invalid timestamps, and negative intervals
    reasons = set(quarantine_df["quarantine_reason"].unique())
    assert "Duplicate ticket_id" in reasons
    assert "Invalid created_timestamp" in reasons or "Invalid resolved_timestamp" in reasons
    assert "Negative time interval" in reasons

    # Verify no negative resolution or response times survive into fact_tickets
    resolved_times = fact_df["resolution_time_hours"].dropna()
    assert (resolved_times >= 0).all()

    # Verify dimension tables match foreign keys
    assert set(fact_df["priority_id"]).issubset(set(dims["dim_priority"]["priority_id"]))
    assert set(fact_df["category_id"]).issubset(set(dims["dim_category"]["category_id"]))
    assert set(fact_df["team_id"]).issubset(set(dims["dim_team"]["team_id"]))
    assert len(dq_summary) >= 8
