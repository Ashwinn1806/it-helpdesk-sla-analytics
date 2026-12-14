"""Central configuration, SLA targets, paths, and Oracle DB settings."""

from pathlib import Path
import os
from datetime import datetime
from dotenv import load_dotenv

# Resolve project root relative to this file (src/config.py -> project root)
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_RAW_DIR = BASE_DIR / "data" / "raw"
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"
SQL_DIR = BASE_DIR / "sql"
POWERBI_DIR = BASE_DIR / "powerbi"
SCREENSHOTS_DIR = POWERBI_DIR / "screenshots"

RAW_TICKETS_FILE = DATA_RAW_DIR / "helpdesk_tickets_raw.csv"
CLEAN_TICKETS_FILE = DATA_PROCESSED_DIR / "fact_tickets.csv"
QUARANTINE_FILE = DATA_PROCESSED_DIR / "quarantined_tickets.csv"
DQ_SUMMARY_FILE = DATA_PROCESSED_DIR / "data_quality_summary.csv"
KPI_SUMMARY_FILE = DATA_PROCESSED_DIR / "kpi_summary.json"
SAMPLE_20_FILE = DATA_PROCESSED_DIR / "manual_validation_20_tickets.csv"

# Fixed random seed and deterministic reference timestamp for ticket aging
RANDOM_SEED = 42
REFERENCE_TIMESTAMP = datetime(2026, 1, 1, 0, 0, 0)

# Primary SLA targets in calendar hours
SLA_TARGETS_HOURS = {
    "P1 - Critical": 4.0,
    "P2 - High": 8.0,
    "P3 - Medium": 24.0,
    "P4 - Low": 72.0,
}

# First-response SLA targets in calendar hours (secondary metric)
RESPONSE_SLA_TARGETS_HOURS = {
    "P1 - Critical": 0.5,
    "P2 - High": 1.0,
    "P3 - Medium": 4.0,
    "P4 - Low": 8.0,
}

VALID_PRIORITIES = list(SLA_TARGETS_HOURS.keys())

VALID_CATEGORIES = [
    "Hardware",
    "Software",
    "Network",
    "Access Management",
    "Email",
    "Security",
    "Database",
    "Infrastructure",
]

RESOLVED_STATUSES = {"Closed", "Resolved"}
OPEN_STATUSES = {"Open", "In Progress", "Pending User", "Reopened"}


def get_oracle_config() -> dict:
    """Return Oracle connection parameters loaded from environment variables."""
    return {
        "user": os.getenv("ORACLE_USER", "helpdesk_user"),
        "password": os.getenv("ORACLE_PASSWORD", ""),
        "host": os.getenv("ORACLE_HOST", "localhost"),
        "port": int(os.getenv("ORACLE_PORT", "1521")),
        "service": os.getenv("ORACLE_SERVICE", "FREEPDB1"),
    }
