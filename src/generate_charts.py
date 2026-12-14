"""Generate genuine Python analytical summary charts from processed datasets."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

from src.config import BASE_DIR, CLEAN_TICKETS_FILE, DQ_SUMMARY_FILE

FIGURES_DIR = BASE_DIR / "docs" / "figures"

plt.rcParams.update(
    {
        "figure.facecolor": "#F8FAFC",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#CBD5E1",
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "font.size": 9,
    }
)


def make_charts() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEAN_TICKETS_FILE)
    dq = pd.read_csv(DQ_SUMMARY_FILE)
    df["created_timestamp"] = pd.to_datetime(df["created_timestamp"])
    df["year_month"] = df["created_timestamp"].dt.strftime("%Y-%m")

    resolved = df[df["is_resolved"] == 1]

    # 1. Executive Overview: Monthly volume & SLA Compliance + Status split
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    monthly = (
        df.groupby("year_month")
        .agg(
            total=("ticket_id", "count"),
            met=("is_sla_met", "sum"),
            res=("is_resolved", "sum"),
        )
        .reset_index()
    )
    monthly["sla_pct"] = monthly["met"] / monthly["res"] * 100.0

    ax1 = axes[0]
    ax1.bar(monthly["year_month"], monthly["total"], color="#0F766E", alpha=0.85, label="Total Tickets")
    ax1.set_title("Monthly Ticket Volume & SLA Compliance %")
    ax1.tick_params(axis="x", rotation=45)
    ax1.set_ylabel("Tickets")
    ax1_t = ax1.twinx()
    ax1_t.plot(monthly["year_month"], monthly["sla_pct"], color="#DC2626", marker="o", linewidth=2, label="SLA Compliance %")
    ax1_t.set_ylim(60, 100)
    ax1_t.set_ylabel("SLA Compliance %")

    sla_counts = df["sla_status"].value_counts()
    axes[1].pie(
        sla_counts.values,
        labels=sla_counts.index,
        autopct="%1.1f%%",
        colors=["#059669", "#DC2626", "#D97706", "#2563EB"],
        startangle=140,
    )
    axes[1].set_title("Ticket Breakdown by SLA Status")
    fig.suptitle("IT Help-Desk Executive Overview (Python Analytical Output)", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "01_executive_overview.png", dpi=150)
    plt.close(fig)

    # 2. SLA Performance: Priority Compliance & Resolution Time Distribution
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    prio_order = ["P1 - Critical", "P2 - High", "P3 - Medium", "P4 - Low"]
    prio = (
        resolved.groupby("priority")
        .agg(met=("is_sla_met", "sum"), breached=("is_sla_breached", "sum"), total=("ticket_id", "count"))
        .reindex(prio_order)
    )
    prio["compliance_pct"] = prio["met"] / prio["total"] * 100.0

    bars = axes[0].bar(prio.index, prio["compliance_pct"], color=["#DC2626", "#D97706", "#2563EB", "#0F766E"])
    axes[0].set_ylim(0, 105)
    axes[0].set_title("SLA Compliance % by Priority")
    axes[0].set_ylabel("Compliance %")
    axes[0].tick_params(axis="x", rotation=15)
    for b in bars:
        axes[0].text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{b.get_height():.1f}%", ha="center")

    axes[1].hist(resolved["resolution_time_hours"].clip(upper=100), bins=25, color="#2563EB", edgecolor="white")
    axes[1].set_title("Resolution Time Distribution (Capped at 100h)")
    axes[1].set_xlabel("Resolution Time (Calendar Hours)")
    axes[1].set_ylabel("Resolved Tickets")
    fig.suptitle("SLA Performance Analysis (Python Analytical Output)", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "02_sla_performance.png", dpi=150)
    plt.close(fig)

    # 3. Ticket Analysis: Category & Team Volume
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    cat_counts = df["category"].value_counts().sort_values()
    axes[0].barh(cat_counts.index, cat_counts.values, color="#0891B2")
    axes[0].set_title("Tickets by Category")
    axes[0].set_xlabel("Ticket Count")

    team_counts = df["assigned_team"].value_counts().sort_values()
    axes[1].barh(team_counts.index, team_counts.values, color="#4F46E5")
    axes[1].set_title("Tickets by Assigned Team")
    axes[1].set_xlabel("Ticket Count")
    fig.suptitle("Ticket Volume by Category & Team (Python Analytical Output)", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "03_ticket_analysis.png", dpi=150)
    plt.close(fig)

    # 4. Data Quality Issues
    fig, ax = plt.subplots(figsize=(10, 5))
    dq_sorted = dq.sort_values("record_count")
    colors = dq_sorted["severity"].map({"High": "#DC2626", "Medium": "#D97706", "Info": "#2563EB"})
    ax.barh(dq_sorted["metric_name"], dq_sorted["record_count"], color=colors)
    ax.set_title("Data Quality Audit Summary (5,370 Raw Records)")
    ax.set_xlabel("Affected Record Count")
    for idx, val in enumerate(dq_sorted["record_count"]):
        ax.text(val + 8, idx, str(val), va="center")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "04_data_quality.png", dpi=150)
    plt.close(fig)

    print(f"Generated 4 Python analytical charts -> {FIGURES_DIR}")


if __name__ == "__main__":
    make_charts()
