"""Clean raw help-desk tickets, standardize fields, and build star-schema datasets."""

import pandas as pd

from src.config import (
    CLEAN_TICKETS_FILE,
    DATA_PROCESSED_DIR,
    RAW_TICKETS_FILE,
    REFERENCE_TIMESTAMP,
    RESPONSE_SLA_TARGETS_HOURS,
    SAMPLE_20_FILE,
    SLA_TARGETS_HOURS,
)
from src.data_quality import profile_and_quarantine, save_quality_outputs
from src.sla_calculations import apply_sla_calculations

PRIORITY_ALIASES = {
    "p1": "P1 - Critical",
    "p1 - critical": "P1 - Critical",
    "critical": "P1 - Critical",
    "p2": "P2 - High",
    "p2 - high": "P2 - High",
    "high": "P2 - High",
    "p3": "P3 - Medium",
    "p3 - medium": "P3 - Medium",
    "medium": "P3 - Medium",
    "p4": "P4 - Low",
    "p4 - low": "P4 - Low",
    "low": "P4 - Low",
}

CATEGORY_CANONICAL = {
    "hardware": "Hardware",
    "software": "Software",
    "network": "Network",
    "access management": "Access Management",
    "email": "Email",
    "security": "Security",
    "database": "Database",
    "infrastructure": "Infrastructure",
}


def standardize_priority(val: object) -> str:
    """Normalize priority strings and default missing values to 'P3 - Medium'."""
    if pd.isna(val) or str(val).strip() == "":
        return "P3 - Medium"
    cleaned = str(val).strip().lower()
    return PRIORITY_ALIASES.get(cleaned, "P3 - Medium")


def standardize_category(val: object) -> str:
    """Normalize category casing/whitespace and impute missing values as 'Uncategorized'."""
    if pd.isna(val) or str(val).strip() == "":
        return "Uncategorized"
    cleaned = str(val).strip().lower()
    return CATEGORY_CANONICAL.get(cleaned, str(val).strip().title())


def build_dimensions(fact_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Build normalized star-schema dimension tables from cleaned tickets."""
    dim_priority = pd.DataFrame(
        [
            {"priority_id": 1, "priority_name": "P1 - Critical", "severity_rank": 1},
            {"priority_id": 2, "priority_name": "P2 - High", "severity_rank": 2},
            {"priority_id": 3, "priority_name": "P3 - Medium", "severity_rank": 3},
            {"priority_id": 4, "priority_name": "P4 - Low", "severity_rank": 4},
        ]
    )

    dim_sla_policy = pd.DataFrame(
        [
            {
                "sla_policy_id": idx,
                "priority_id": idx,
                "priority_name": p,
                "response_target_hours": RESPONSE_SLA_TARGETS_HOURS[p],
                "resolution_target_hours": SLA_TARGETS_HOURS[p],
                "calendar_basis": "24x7 Calendar Hours",
            }
            for idx, p in enumerate(SLA_TARGETS_HOURS.keys(), start=1)
        ]
    )

    unique_categories = sorted(fact_df["category"].unique())
    dim_category = pd.DataFrame(
        [
            {"category_id": idx, "category_name": cat}
            for idx, cat in enumerate(unique_categories, start=1)
        ]
    )

    unique_teams = sorted(fact_df["assigned_team"].unique())
    dim_team = pd.DataFrame(
        [
            {"team_id": idx, "team_name": team}
            for idx, team in enumerate(unique_teams, start=1)
        ]
    )

    dates = pd.Series(sorted(fact_df["created_timestamp"].dt.normalize().unique()))
    dim_date = pd.DataFrame(
        {
            "date_key": dates.dt.strftime("%Y%m%d").astype(int),
            "full_date": dates.dt.strftime("%Y-%m-%d"),
            "year_num": dates.dt.year,
            "quarter_num": dates.dt.quarter,
            "month_num": dates.dt.month,
            "month_name": dates.dt.strftime("%b"),
            "year_month": dates.dt.strftime("%Y-%m"),
            "day_of_week": dates.dt.day_name(),
            "is_weekend": (dates.dt.day_of_week >= 5).astype(int),
        }
    )

    return {
        "dim_priority": dim_priority,
        "dim_sla_policy": dim_sla_policy,
        "dim_category": dim_category,
        "dim_team": dim_team,
        "dim_date": dim_date,
    }


def clean_and_transform(raw_df: pd.DataFrame, reference_ts=REFERENCE_TIMESTAMP) -> tuple[pd.DataFrame, dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame]:
    """Run full cleaning, data-quality auditing, SLA calculation, and star-schema construction."""
    valid_df, quarantine_df, dq_summary_df = profile_and_quarantine(raw_df)

    valid_df["created_timestamp"] = pd.to_datetime(valid_df["created_timestamp"])
    valid_df["first_response_timestamp"] = pd.to_datetime(valid_df["first_response_timestamp"], errors="coerce")
    valid_df["resolved_timestamp"] = pd.to_datetime(valid_df["resolved_timestamp"], errors="coerce")

    valid_df["priority"] = valid_df["priority"].apply(standardize_priority)
    valid_df["category"] = valid_df["category"].apply(standardize_category)
    valid_df["subcategory"] = valid_df["subcategory"].fillna("General").astype(str).str.strip()
    valid_df["assigned_team"] = valid_df["assigned_team"].fillna("Service Desk L1").astype(str).str.strip()
    valid_df["assigned_technician"] = valid_df["assigned_technician"].fillna("Unassigned").astype(str).str.strip()
    valid_df["ticket_status"] = valid_df["ticket_status"].astype(str).str.strip()
    valid_df["reopen_count"] = pd.to_numeric(valid_df["reopen_count"], errors="coerce").fillna(0).astype(int)
    valid_df["customer_satisfaction_rating"] = pd.to_numeric(
        valid_df["customer_satisfaction_rating"], errors="coerce"
    )

    fact_df = apply_sla_calculations(valid_df, reference_ts=reference_ts)

    dims = build_dimensions(fact_df)

    # Attach star-schema surrogate keys
    p_map = dict(zip(dims["dim_priority"]["priority_name"], dims["dim_priority"]["priority_id"]))
    c_map = dict(zip(dims["dim_category"]["category_name"], dims["dim_category"]["category_id"]))
    t_map = dict(zip(dims["dim_team"]["team_name"], dims["dim_team"]["team_id"]))

    fact_df["priority_id"] = fact_df["priority"].map(p_map)
    fact_df["sla_policy_id"] = fact_df["priority_id"]
    fact_df["category_id"] = fact_df["category"].map(c_map)
    fact_df["team_id"] = fact_df["assigned_team"].map(t_map)
    fact_df["date_key"] = fact_df["created_timestamp"].dt.strftime("%Y%m%d").astype(int)

    fact_df = fact_df.sort_values("ticket_id").reset_index(drop=True)
    return fact_df, dims, quarantine_df, dq_summary_df


def create_20_ticket_validation_sample(fact_df: pd.DataFrame) -> pd.DataFrame:
    """Select 20 diverse tickets covering Met, Breached, Reopened, Open, and Weekend cases."""
    slices = [
        fact_df[(fact_df["sla_status"] == "Met") & (fact_df["reopen_count"] == 0)].head(6),
        fact_df[(fact_df["sla_status"] == "Breached") & (fact_df["reopen_count"] == 0)].head(5),
        fact_df[(fact_df["reopen_count"] > 0) & (fact_df["is_resolved"] == 1)].head(3),
        fact_df[fact_df["is_resolved"] == 0].head(4),
        fact_df[(fact_df["is_weekend"] == 1) & (fact_df["is_resolved"] == 1)].head(2),
    ]
    sample = pd.concat(slices).drop_duplicates(subset=["ticket_id"]).head(20).copy()
    # Fill remaining if fewer than 20 due to overlap
    if len(sample) < 20:
        extra = fact_df[~fact_df["ticket_id"].isin(sample["ticket_id"])].head(20 - len(sample))
        sample = pd.concat([sample, extra], ignore_index=True)

    cols = [
        "ticket_id",
        "priority",
        "ticket_status",
        "created_timestamp",
        "resolved_timestamp",
        "reopen_count",
        "is_weekend",
        "sla_target_hours",
        "resolution_time_hours",
        "ticket_age_hours",
        "sla_status",
    ]
    return sample[cols].reset_index(drop=True)


def main() -> None:
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    raw_df = pd.read_csv(RAW_TICKETS_FILE)
    fact_df, dims, quarantine_df, dq_summary_df = clean_and_transform(raw_df)

    # Drop raw helper columns before saving authoritative clean fact table
    drop_cols = [c for c in ["resolution_time"] if c in fact_df.columns]
    fact_export = fact_df.drop(columns=drop_cols)
    fact_export.to_csv(CLEAN_TICKETS_FILE, index=False)

    for name, dim_df in dims.items():
        dim_df.to_csv(DATA_PROCESSED_DIR / f"{name}.csv", index=False)

    save_quality_outputs(quarantine_df, dq_summary_df)

    sample_20 = create_20_ticket_validation_sample(fact_export)
    sample_20.to_csv(SAMPLE_20_FILE, index=False)

    print(f"Cleaned fact tickets: {len(fact_export)} rows -> {CLEAN_TICKETS_FILE}")
    print(f"Quarantined records: {len(quarantine_df)} rows -> {DATA_PROCESSED_DIR / 'quarantined_tickets.csv'}")
    print(f"20-ticket validation sample -> {SAMPLE_20_FILE}")


if __name__ == "__main__":
    main()
