"""Generate a reproducible synthetic IT help-desk dataset with realistic edge cases."""

from datetime import datetime, timedelta
import numpy as np
import pandas as pd

from src.config import DATA_RAW_DIR, RANDOM_SEED, RAW_TICKETS_FILE, SLA_TARGETS_HOURS

CATEGORY_MAP = {
    "Hardware": {
        "subcategories": ["Laptop", "Monitor", "Printer", "Docking Station", "Peripherals"],
        "team": "Endpoint Engineering",
        "technicians": ["Aarav Mehta", "Priya Nair", "Rohan Kulkarni", "Sneha Iyer"],
    },
    "Software": {
        "subcategories": ["OS Patch", "MS Office", "ERP Client", "Browser Issue", "License Error"],
        "team": "Service Desk L1",
        "technicians": ["Karan Sharma", "Neha Verma", "Vikram Joshi", "Ananya Rao"],
    },
    "Network": {
        "subcategories": ["VPN Disconnect", "Wi-Fi Drop", "LAN Port", "Proxy Timeout", "DNS Error"],
        "team": "Network Operations",
        "technicians": ["Siddharth Bose", "Divya Menon", "Arjun Kapoor"],
    },
    "Access Management": {
        "subcategories": ["Password Reset", "MFA Token", "AD Group Access", "SSO Lockout"],
        "team": "IAM & Access Team",
        "technicians": ["Rahul Gupta", "Meera Krishnan", "Nikhil Tiwari"],
    },
    "Email": {
        "subcategories": ["Outlook Sync", "Shared Mailbox", "Spam Filter", "Calendar Sharing"],
        "team": "Service Desk L1",
        "technicians": ["Karan Sharma", "Neha Verma", "Pooja Bansal"],
    },
    "Security": {
        "subcategories": ["Phishing Alert", "Endpoint Quarantine", "USB Policy", "Privilege Escalation"],
        "team": "Cybersecurity SOC",
        "technicians": ["Aditya Saxena", "Ritu Malhotra", "Kabir Bhatia"],
    },
    "Database": {
        "subcategories": ["Query Timeout", "Connection Pool", "Backup Failure", "Schema Lock"],
        "team": "Database Administration",
        "technicians": ["Manish Kulkarni", "Shreya Chatterjee", "Varun Desai"],
    },
    "Infrastructure": {
        "subcategories": ["VM Down", "Storage Full", "Load Balancer", "Certificate Expiry"],
        "team": "Cloud & Infrastructure",
        "technicians": ["Deepak Pillai", "Tanvi Kulkarni", "Harsh Vardhan"],
    },
}

PRIORITY_WEIGHTS = {
    "P1 - Critical": 0.08,
    "P2 - High": 0.22,
    "P3 - Medium": 0.45,
    "P4 - Low": 0.25,
}

CATEGORY_WEIGHTS = [0.16, 0.22, 0.14, 0.18, 0.10, 0.07, 0.06, 0.07]


def generate_raw_tickets(n_unique: int = 5250, n_duplicates: int = 120, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Create n_unique synthetic tickets plus n_duplicates duplicate rows and data defects."""
    rng = np.random.default_rng(seed)
    start_dt = datetime(2025, 1, 1, 0, 0, 0)
    total_seconds_year = 365 * 24 * 3600

    priorities = list(PRIORITY_WEIGHTS.keys())
    p_probs = list(PRIORITY_WEIGHTS.values())
    categories = list(CATEGORY_MAP.keys())

    rows = []
    for i in range(1, n_unique + 1):
        ticket_id = f"INC-{i:05d}"

        # Spread tickets across all 12 months with slight Q4 uptick
        offset_sec = int(rng.integers(0, total_seconds_year))
        created_dt = start_dt + timedelta(seconds=offset_sec)
        # Bias slightly toward business hours (08:00-19:00), still keeping night/weekend tickets
        if rng.random() < 0.72:
            created_dt = created_dt.replace(hour=int(rng.integers(8, 19)))

        priority = str(rng.choice(priorities, p=p_probs))
        category = str(rng.choice(categories, p=CATEGORY_WEIGHTS))
        cat_info = CATEGORY_MAP[category]
        subcategory = str(rng.choice(cat_info["subcategories"]))
        assigned_team = cat_info["team"]
        assigned_technician = str(rng.choice(cat_info["technicians"]))

        sla_target = SLA_TARGETS_HOURS[priority]

        # First response delay (hours)
        resp_hours = float(np.round(rng.gamma(shape=1.4, scale=sla_target * 0.08) + 0.08, 2))
        first_resp_dt = created_dt + timedelta(hours=resp_hours)

        # Ticket lifecycle status (~89% resolved/closed, ~11% still open/in progress/reopened)
        status_roll = rng.random()
        if status_roll < 0.62:
            ticket_status = "Closed"
        elif status_roll < 0.89:
            ticket_status = "Resolved"
        elif status_roll < 0.94:
            ticket_status = "In Progress"
        elif status_roll < 0.97:
            ticket_status = "Pending User"
        elif status_roll < 0.99:
            ticket_status = "Open"
        else:
            ticket_status = "Reopened"

        # Reopen count (higher chance of reopens on complex priorities/categories)
        reopen_roll = rng.random()
        if reopen_roll < 0.87:
            reopen_count = 0
        elif reopen_roll < 0.95:
            reopen_count = 1
        elif reopen_roll < 0.985:
            reopen_count = 2
        else:
            reopen_count = 3

        if ticket_status == "Reopened" and reopen_count == 0:
            reopen_count = 1

        if ticket_status in {"Closed", "Resolved"}:
            # Base resolution time around 35%-75% of SLA, plus occasional breaches (~15-25%)
            breach_prob = {"P1 - Critical": 0.24, "P2 - High": 0.20, "P3 - Medium": 0.15, "P4 - Low": 0.10}[priority]
            if rng.random() < breach_prob or reopen_count >= 2:
                # Breached resolution (1.05x to 2.6x SLA target)
                res_hours = float(np.round(sla_target * rng.uniform(1.05, 2.6) + reopen_count * 2.5, 2))
            else:
                # Within SLA (10% to 95% of SLA target)
                res_hours = float(np.round(max(resp_hours + 0.15, sla_target * rng.uniform(0.10, 0.94)), 2))

            # Ensure final resolution happens after first response
            res_hours = max(res_hours, resp_hours + 0.10)
            resolved_dt = created_dt + timedelta(hours=res_hours)
            resolved_str = resolved_dt.strftime("%Y-%m-%d %H:%M:%S")
            raw_res_time = round(res_hours, 2)
            raw_sla_status = "Met" if res_hours <= sla_target else "Breached"

            # CSAT tends to be lower when SLA is breached or ticket reopened
            if raw_sla_status == "Breached" or reopen_count > 0:
                csat = float(rng.choice([1, 2, 3, 4, np.nan], p=[0.18, 0.30, 0.30, 0.12, 0.10]))
            else:
                csat = float(rng.choice([3, 4, 5, np.nan], p=[0.12, 0.35, 0.45, 0.08]))
        else:
            resolved_str = ""
            raw_res_time = np.nan
            raw_sla_status = "Pending"
            csat = np.nan

        rows.append(
            {
                "ticket_id": ticket_id,
                "created_timestamp": created_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "first_response_timestamp": first_resp_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "resolved_timestamp": resolved_str,
                "priority": priority,
                "category": category,
                "subcategory": subcategory,
                "assigned_team": assigned_team,
                "assigned_technician": assigned_technician,
                "ticket_status": ticket_status,
                "reopen_count": reopen_count,
                "customer_satisfaction_rating": csat,
                "resolution_time": raw_res_time,
                "sla_status": raw_sla_status,
            }
        )

    df = pd.DataFrame(rows)

    # --- Inject realistic data quality edge cases at deterministic indices ---
    # 1. Missing resolution timestamps on otherwise 'Resolved'/'Closed' tickets (40 rows)
    resolved_idx = df.index[df["ticket_status"].isin(["Closed", "Resolved"])].to_numpy()
    missing_res_idx = rng.choice(resolved_idx, size=40, replace=False)
    df.loc[missing_res_idx, "resolved_timestamp"] = ""
    df.loc[missing_res_idx, "resolution_time"] = np.nan

    # 2. Negative time intervals (35 rows: resolved_timestamp < created_timestamp)
    remaining_resolved = np.setdiff1d(resolved_idx, missing_res_idx)
    neg_idx = rng.choice(remaining_resolved, size=35, replace=False)
    for idx in neg_idx:
        c_dt = datetime.strptime(df.at[idx, "created_timestamp"], "%Y-%m-%d %H:%M:%S")
        bad_res = c_dt - timedelta(hours=float(rng.uniform(1.0, 10.0)))
        df.at[idx, "resolved_timestamp"] = bad_res.strftime("%Y-%m-%d %H:%M:%S")
        df.at[idx, "resolution_time"] = round((bad_res - c_dt).total_seconds() / 3600.0, 2)

    # 3. Invalid / unparseable timestamps (30 rows)
    non_neg_idx = np.setdiff1d(df.index.to_numpy(), neg_idx)
    bad_ts_idx = rng.choice(non_neg_idx, size=30, replace=False)
    bad_ts_strings = ["2025-13-45 99:00:00", "INVALID_DATE", "N/A", "2025/99/01"]
    for pos, idx in enumerate(bad_ts_idx):
        if pos % 2 == 0:
            df.at[idx, "created_timestamp"] = bad_ts_strings[pos % len(bad_ts_strings)]
        else:
            df.at[idx, "resolved_timestamp"] = bad_ts_strings[pos % len(bad_ts_strings)]

    # 4. Missing categories (60 rows) & messy category casing (40 rows)
    valid_cat_pool = np.setdiff1d(df.index.to_numpy(), bad_ts_idx)
    miss_cat_idx = rng.choice(valid_cat_pool, size=60, replace=False)
    df.loc[miss_cat_idx, "category"] = np.nan
    messy_cat_idx = rng.choice(np.setdiff1d(valid_cat_pool, miss_cat_idx), size=40, replace=False)
    for idx in messy_cat_idx:
        df.at[idx, "category"] = f"  {str(df.at[idx, 'category']).lower()} "

    # 5. Missing priorities (50 rows) & messy priority formats (45 rows)
    miss_pri_idx = rng.choice(valid_cat_pool, size=50, replace=False)
    df.loc[miss_pri_idx, "priority"] = np.nan
    messy_pri_idx = rng.choice(np.setdiff1d(valid_cat_pool, miss_pri_idx), size=45, replace=False)
    messy_map = {
        "P1 - Critical": "p1",
        "P2 - High": "HIGH",
        "P3 - Medium": "medium",
        "P4 - Low": "p4 - low",
    }
    for idx in messy_pri_idx:
        df.at[idx, "priority"] = messy_map[str(df.at[idx, "priority"])]

    # 6. Duplicate records (120 exact copies appended and shuffled)
    dup_sample = df.sample(n=n_duplicates, random_state=seed)
    df_full = pd.concat([df, dup_sample], ignore_index=True)
    df_full = df_full.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    return df_full


def main() -> None:
    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_raw_tickets()
    df.to_csv(RAW_TICKETS_FILE, index=False)
    print(f"Generated {len(df)} raw ticket records -> {RAW_TICKETS_FILE}")


if __name__ == "__main__":
    main()
