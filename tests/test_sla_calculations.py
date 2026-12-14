"""Unit tests for SLA calculations, edge cases, and 20-ticket manual validation."""

from datetime import datetime
import pandas as pd
import pytest

from src.sla_calculations import apply_sla_calculations, calculate_calendar_hours


def test_calculate_calendar_hours_basic():
    start = pd.Timestamp("2025-05-01 09:00:00")
    end = pd.Timestamp("2025-05-01 13:30:00")
    assert calculate_calendar_hours(start, end) == 4.5
    assert calculate_calendar_hours(start, pd.NaT) is None


def test_sla_priority_boundaries_and_edge_cases():
    ref_ts = datetime(2025, 5, 10, 12, 0, 0)
    rows = [
        # 1. P1 exact boundary (4.0h -> Met)
        {
            "ticket_id": "T-1",
            "created_timestamp": "2025-05-01 08:00:00",
            "first_response_timestamp": "2025-05-01 08:15:00",
            "resolved_timestamp": "2025-05-01 12:00:00",
            "priority": "P1 - Critical",
            "ticket_status": "Closed",
            "reopen_count": 0,
        },
        # 2. P1 breached (4.25h -> Breached)
        {
            "ticket_id": "T-2",
            "created_timestamp": "2025-05-01 08:00:00",
            "first_response_timestamp": "2025-05-01 08:20:00",
            "resolved_timestamp": "2025-05-01 12:15:00",
            "priority": "P1 - Critical",
            "ticket_status": "Resolved",
            "reopen_count": 0,
        },
        # 3. Reopened ticket uses final resolution timestamp (10h vs 8h P2 -> Breached)
        {
            "ticket_id": "T-3",
            "created_timestamp": "2025-05-01 08:00:00",
            "first_response_timestamp": "2025-05-01 08:30:00",
            "resolved_timestamp": "2025-05-01 18:00:00",
            "priority": "P2 - High",
            "ticket_status": "Closed",
            "reopen_count": 2,
        },
        # 4. Unresolved open ticket: NULL resolution_time, separate ticket_age_hours
        {
            "ticket_id": "T-4",
            "created_timestamp": "2025-05-09 12:00:00",
            "first_response_timestamp": "2025-05-09 13:00:00",
            "resolved_timestamp": "",
            "priority": "P3 - Medium",
            "ticket_status": "In Progress",
            "reopen_count": 0,
        },
        # 5. Ticket marked Closed but missing resolved_timestamp -> treated as unresolved, NOT 0 hours
        {
            "ticket_id": "T-5",
            "created_timestamp": "2025-05-10 00:00:00",
            "first_response_timestamp": "2025-05-10 01:00:00",
            "resolved_timestamp": "",
            "priority": "P4 - Low",
            "ticket_status": "Closed",
            "reopen_count": 0,
        },
        # 6. Weekend ticket measured in calendar hours (Sat 10:00 to Sun 10:00 = 24.0h -> Met for P3)
        {
            "ticket_id": "T-6",
            "created_timestamp": "2025-05-03 10:00:00",
            "first_response_timestamp": "2025-05-03 11:00:00",
            "resolved_timestamp": "2025-05-04 10:00:00",
            "priority": "P3 - Medium",
            "ticket_status": "Resolved",
            "reopen_count": 0,
        },
    ]
    df = pd.DataFrame(rows)
    for col in ["created_timestamp", "first_response_timestamp", "resolved_timestamp"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    out = apply_sla_calculations(df, reference_ts=ref_ts).set_index("ticket_id")

    assert out.at["T-1", "resolution_time_hours"] == 4.0
    assert out.at["T-1", "sla_status"] == "Met"
    assert out.at["T-2", "sla_status"] == "Breached"
    assert out.at["T-3", "resolution_time_hours"] == 10.0
    assert out.at["T-3", "sla_status"] == "Breached"
    assert out.at["T-3", "is_reopened"] == 1

    # Unresolved checks: never 0 resolution time, tracked by ticket age
    assert pd.isna(out.at["T-4", "resolution_time_hours"])
    assert out.at["T-4", "is_resolved"] == 0
    assert out.at["T-4", "ticket_age_hours"] == 24.0
    assert out.at["T-4", "sla_status"] == "Open - Within SLA"

    assert pd.isna(out.at["T-5", "resolution_time_hours"])
    assert out.at["T-5", "is_resolved"] == 0
    assert out.at["T-5", "ticket_age_hours"] == 12.0

    # Weekend calendar-hour check
    assert out.at["T-6", "is_weekend"] == 1
    assert out.at["T-6", "resolution_time_hours"] == 24.0
    assert out.at["T-6", "sla_status"] == "Met"


def test_manual_20_ticket_validation():
    """Manually verify SLA math across 20 diverse tickets (P1-P4, Met, Breached, Reopened, Open, Weekend)."""
    ref_ts = datetime(2025, 6, 10, 0, 0, 0)
    # (ticket_id, priority, status, created, resolved, reopen, exp_res_hrs, exp_age_hrs, exp_sla)
    cases = [
        ("V-01", "P1 - Critical", "Closed", "2025-06-01 08:00:00", "2025-06-01 10:30:00", 0, 2.5, None, "Met"),
        ("V-02", "P1 - Critical", "Resolved", "2025-06-01 08:00:00", "2025-06-01 12:00:00", 0, 4.0, None, "Met"),
        ("V-03", "P1 - Critical", "Closed", "2025-06-01 08:00:00", "2025-06-01 13:00:00", 0, 5.0, None, "Breached"),
        ("V-04", "P1 - Critical", "Closed", "2025-06-02 09:00:00", "2025-06-02 15:30:00", 1, 6.5, None, "Breached"),
        ("V-05", "P1 - Critical", "Open", "2025-06-09 21:00:00", "", 0, None, 3.0, "Open - Within SLA"),
        ("V-06", "P2 - High", "Closed", "2025-06-03 09:00:00", "2025-06-03 17:00:00", 0, 8.0, None, "Met"),
        ("V-07", "P2 - High", "Resolved", "2025-06-03 09:00:00", "2025-06-03 18:30:00", 0, 9.5, None, "Breached"),
        ("V-08", "P2 - High", "Closed", "2025-06-04 10:00:00", "2025-06-04 15:00:00", 1, 5.0, None, "Met"),
        ("V-09", "P2 - High", "In Progress", "2025-06-09 12:00:00", "", 0, None, 12.0, "Open - Overdue"),
        ("V-10", "P2 - High", "Reopened", "2025-06-09 20:00:00", "", 2, None, 4.0, "Open - Within SLA"),
        ("V-11", "P3 - Medium", "Closed", "2025-06-05 08:00:00", "2025-06-06 08:00:00", 0, 24.0, None, "Met"),
        ("V-12", "P3 - Medium", "Resolved", "2025-06-05 08:00:00", "2025-06-06 10:00:00", 0, 26.0, None, "Breached"),
        ("V-13", "P3 - Medium", "Closed", "2025-06-07 10:00:00", "2025-06-08 04:00:00", 0, 18.0, None, "Met"),
        ("V-14", "P3 - Medium", "Closed", "2025-06-07 10:00:00", "2025-06-08 16:00:00", 1, 30.0, None, "Breached"),
        ("V-15", "P3 - Medium", "Pending User", "2025-06-08 00:00:00", "", 0, None, 48.0, "Open - Overdue"),
        ("V-16", "P4 - Low", "Closed", "2025-06-01 00:00:00", "2025-06-04 00:00:00", 0, 72.0, None, "Met"),
        ("V-17", "P4 - Low", "Resolved", "2025-06-01 00:00:00", "2025-06-04 12:00:00", 0, 84.0, None, "Breached"),
        ("V-18", "P4 - Low", "Closed", "2025-06-02 12:00:00", "2025-06-03 12:00:00", 2, 24.0, None, "Met"),
        ("V-19", "P4 - Low", "Open", "2025-06-08 00:00:00", "", 0, None, 48.0, "Open - Within SLA"),
        ("V-20", "P4 - Low", "Closed", "2025-06-05 00:00:00", "", 0, None, 120.0, "Open - Overdue"),
    ]

    df = pd.DataFrame(
        [
            {
                "ticket_id": c[0],
                "priority": c[1],
                "ticket_status": c[2],
                "created_timestamp": c[3],
                "first_response_timestamp": c[3],
                "resolved_timestamp": c[4],
                "reopen_count": c[5],
            }
            for c in cases
        ]
    )
    for col in ["created_timestamp", "first_response_timestamp", "resolved_timestamp"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    out = apply_sla_calculations(df, reference_ts=ref_ts).set_index("ticket_id")

    for tid, _, _, _, _, _, exp_res, exp_age, exp_sla in cases:
        if exp_res is None:
            assert pd.isna(out.at[tid, "resolution_time_hours"])
        else:
            assert out.at[tid, "resolution_time_hours"] == pytest.approx(exp_res)

        if exp_age is None:
            assert pd.isna(out.at[tid, "ticket_age_hours"])
        else:
            assert out.at[tid, "ticket_age_hours"] == pytest.approx(exp_age)

        assert out.at[tid, "sla_status"] == exp_sla
