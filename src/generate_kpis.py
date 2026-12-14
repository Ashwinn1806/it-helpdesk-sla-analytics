"""Generate summary KPIs and breakdowns from cleaned IT help-desk tickets."""

import json
import pandas as pd

from src.config import CLEAN_TICKETS_FILE, DATA_PROCESSED_DIR, KPI_SUMMARY_FILE


def _group_kpi_table(df: pd.DataFrame, group_col: str) -> list[dict]:
    """Compute consistent group-level ticket volume, MTTR, and SLA compliance."""
    grouped = []
    for key, grp in df.groupby(group_col, dropna=False):
        resolved = grp[grp["is_resolved"] == 1]
        unresolved = grp[grp["is_resolved"] == 0]
        res_count = len(resolved)
        met_count = int((resolved["sla_status"] == "Met").sum())
        breach_count = int((resolved["sla_status"] == "Breached").sum())
        grouped.append(
            {
                group_col: str(key),
                "total_tickets": int(len(grp)),
                "resolved_tickets": int(res_count),
                "open_tickets": int(len(unresolved)),
                "avg_resolution_hours": round(float(resolved["resolution_time_hours"].mean()), 2)
                if res_count > 0
                else None,
                "sla_met_count": met_count,
                "sla_breached_count": breach_count,
                "sla_compliance_pct": round(met_count / res_count * 100.0, 2) if res_count > 0 else 0.0,
                "sla_breach_pct": round(breach_count / res_count * 100.0, 2) if res_count > 0 else 0.0,
            }
        )
    return sorted(grouped, key=lambda r: r["total_tickets"], reverse=True)


def compute_all_kpis(df: pd.DataFrame) -> dict:
    """Calculate executive, priority, category, team, and monthly SLA KPIs."""
    resolved = df[df["is_resolved"] == 1]
    unresolved = df[df["is_resolved"] == 0]

    total_tickets = int(len(df))
    resolved_count = int(len(resolved))
    open_count = int(len(unresolved))
    met_count = int((resolved["sla_status"] == "Met").sum())
    breach_count = int((resolved["sla_status"] == "Breached").sum())
    overdue_open_count = int((unresolved["sla_status"] == "Open - Overdue").sum())

    kpis = {
        "overview": {
            "total_tickets": total_tickets,
            "resolved_tickets": resolved_count,
            "open_tickets": open_count,
            "overdue_open_tickets": overdue_open_count,
            "reopened_tickets": int((df["reopen_count"] > 0).sum()),
            "weekend_tickets": int((df["is_weekend"] == 1).sum()),
            "avg_resolution_hours": round(float(resolved["resolution_time_hours"].mean()), 2)
            if resolved_count > 0
            else 0.0,
            "median_resolution_hours": round(float(resolved["resolution_time_hours"].median()), 2)
            if resolved_count > 0
            else 0.0,
            "avg_open_ticket_age_hours": round(float(unresolved["ticket_age_hours"].mean()), 2)
            if open_count > 0
            else 0.0,
            "sla_met_count": met_count,
            "sla_breached_count": breach_count,
            "sla_compliance_pct": round(met_count / resolved_count * 100.0, 2) if resolved_count > 0 else 0.0,
            "sla_breach_pct": round(breach_count / resolved_count * 100.0, 2) if resolved_count > 0 else 0.0,
            "avg_csat": round(float(df["customer_satisfaction_rating"].mean()), 2),
        },
        "by_priority": _group_kpi_table(df, "priority"),
        "by_category": _group_kpi_table(df, "category"),
        "by_team": _group_kpi_table(df, "assigned_team"),
    }

    df_month = df.copy()
    df_month["year_month"] = pd.to_datetime(df_month["created_timestamp"]).dt.strftime("%Y-%m")
    kpis["by_month"] = sorted(_group_kpi_table(df_month, "year_month"), key=lambda r: r["year_month"])
    return kpis


def main() -> None:
    df = pd.read_csv(CLEAN_TICKETS_FILE)
    kpis = compute_all_kpis(df)
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with open(KPI_SUMMARY_FILE, "w", encoding="utf-8") as f:
        json.dump(kpis, f, indent=2)

    ov = kpis["overview"]
    print("=== EXECUTIVE KPI SUMMARY ===")
    for k, v in ov.items():
        print(f"  {k}: {v}")
    print(f"Saved KPI JSON -> {KPI_SUMMARY_FILE}")


if __name__ == "__main__":
    main()
