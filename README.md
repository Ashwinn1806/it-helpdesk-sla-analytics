# IT Help-Desk Ticket Analysis & SLA Analytics

An end-to-end **IT Operations & Service Management Analytics** pipeline built with **Python 3.13**, **Oracle SQL**, and **Power BI Desktop**. It transforms messy raw help-desk ticket logs into a validated star-schema data warehouse, computes strict calendar-hour SLA compliance metrics, audits data quality defects, and delivers a 4-page interactive dashboard.

---

## 1. Problem Statement & Objectives

IT help-desk exports frequently suffer from duplicate ticket IDs, malformed timestamps, negative resolution durations, missing categories/priorities, reopened tickets, and open tickets mixed with closed records. Evaluating SLA compliance directly on raw exports leads to distorted **Mean Time to Resolve (MTTR)** and inaccurate SLA reporting.

**Objectives:**
1. Generate a reproducible synthetic dataset (`5,370` raw records across `5,250` unique tickets) containing realistic ITSM data anomalies.
2. Build a modular Python ETL pipeline that quarantines invalid records, standardizes fields, and computes calendar-hour SLA compliance and open-ticket aging separately.
3. Model a relational **Star Schema** in Oracle SQL (`FACT_TICKETS` + 5 dimensions) with constraints, indexes, window-function queries, and reporting views.
4. Provide a 4-page **Power BI Desktop** analytics blueprint with DAX measures, Power Query M scripts, and a custom report theme.
5. Validate every calculation using `pytest`, including a **20-ticket manual validation suite**.

---

## 2. System Architecture

```mermaid
flowchart LR
    A["Raw Ticket CSV<br/>(5,370 records)"] --> B["Data Quality Audit<br/>src/data_quality.py"]
    B -->|185 quarantined| Q["quarantined_tickets.csv<br/>data_quality_summary.csv"]
    B -->|5,185 clean| C["Standardization & SLA Engine<br/>src/clean_transform.py<br/>src/sla_calculations.py"]
    C --> D["Star-Schema CSVs<br/>fact_tickets + 5 dims"]
    D --> E["Python KPIs & Charts<br/>src/generate_kpis.py<br/>src/generate_charts.py"]
    D --> F["Oracle Loader<br/>src/load_oracle.py"]
    F --> G["Oracle SQL Warehouse<br/>sql/01..07_*.sql"]
    D --> H["Power BI Desktop<br/>4-Page Dashboard + DAX"]
```

---

## 3. SLA Targets & Methodology

SLA compliance is evaluated in **24×7 calendar hours**:

| Priority | First-Response Target | Resolution SLA Target |
| :--- | :---: | :---: |
| `P1 - Critical` | 0.5 hrs | **4 hrs** |
| `P2 - High` | 1.0 hr | **8 hrs** |
| `P3 - Medium` | 4.0 hrs | **24 hrs** |
| `P4 - Low` | 8.0 hrs | **72 hrs** |

**Key Edge-Case Rules:**
* **Reopened Tickets:** Measured using the **final** resolution timestamp (`684` tickets).
* **Unresolved Tickets:** Never assigned `0` resolution hours; `resolution_time_hours` remains `NULL` and backlog is tracked separately via `ticket_age_hours` against the `2026-01-01 00:00:00` snapshot.
* **Missing Resolution Timestamps on Closed/Resolved Tickets (`43` rows):** Treated as unresolved and flagged (`missing_resolved_ts_flag = 1`).
* **Duplicates (`120`), Invalid Timestamps (`31`), & Negative Intervals (`36`):** Quarantined (`185` total rows excluded) so MTTR and SLA metrics remain accurate.

---

## 4. Key Observed Metrics & Findings

From `data/processed/kpi_summary.json` (`5,185` clean tickets):

| Metric | Observed Value |
| :--- | ---: |
| **Total Clean Tickets** | **5,185** |
| **Resolved Tickets** | **4,559** |
| **Open / Unresolved Tickets** | **626** (`624` overdue) |
| **Average Resolution Time (MTTR)** | **23.06 hrs** (Median: `14.17 hrs`) |
| **SLA Compliance %** | **81.03%** (`3,694` Met) |
| **SLA Breach %** | **18.97%** (`865` Breached) |
| **Reopened Tickets** | **684** (`13.19%`) |
| **Average CSAT** | **3.87 / 5.0** |

### Highlights
* **`P1 - Critical` Needs Urgent Focus:** P1 tickets show the lowest compliance (**68.80%**) with an average resolution time of **4.37 hours** against a **4.0-hour** SLA target, compared to **87.18%** for `P4 - Low`.
* **Workload Concentration:** `Service Desk L1` (`1,754` tickets) and `IAM & Access Team` (`914` tickets) handle over half of total demand, while `Email` (`78.68%`) has the lowest category compliance.

---

## 5. Analytical Visuals

The charts below are generated directly from `data/processed/fact_tickets.csv` and `data_quality_summary.csv` via `python -m src.generate_charts` (Power BI Desktop build guide and DAX measures are in [`powerbi/`](powerbi/Power_BI_Build_Guide.md)):

| Executive Overview (Python Output) | SLA Performance (Python Output) |
| :---: | :---: |
| ![Executive Overview](docs/figures/01_executive_overview.png) | ![SLA Performance](docs/figures/02_sla_performance.png) |

| Ticket Analysis (Python Output) | Data Quality Audit (Python Output) |
| :---: | :---: |
| ![Ticket Analysis](docs/figures/03_ticket_analysis.png) | ![Data Quality](docs/figures/04_data_quality.png) |

---

## 6. Project Structure

```text
it-helpdesk-sla-analytics/
├── data/
│   ├── raw/                  # Raw synthetic dataset (5,370 records)
│   └── processed/            # Star-schema CSVs, quarantine log, DQ & KPI summaries
├── src/
│   ├── config.py             # Paths, SLA targets, environment config
│   ├── generate_data.py      # Reproducible dataset generator (seed=42)
│   ├── data_quality.py       # Anomaly detection & quarantine pipeline
│   ├── sla_calculations.py   # Calendar-hour SLA & aging logic
│   ├── clean_transform.py    # Standardization, star-schema export, 20-ticket sample
│   ├── generate_kpis.py      # JSON KPI summary generator
│   ├── generate_charts.py    # Matplotlib analytical summary figures
│   └── load_oracle.py        # Thin-mode python-oracledb loader & verifier
├── sql/
│   ├── 01_schema.sql         # Oracle DDL (FACT_TICKETS + 5 DIM tables, PK/FK, indexes)
│   ├── 02_insert_data.sql    # Loading guide & SQLcl / Python instructions
│   ├── 03_sla_policies.sql   # Idempotent MERGE seeds for P1-P4 policies
│   ├── 04_analytics_queries.sql # Window functions (RANK, LAG, rolling AVG) & CASE queries
│   ├── 05_analytics_views.sql   # 7 reporting views (VW_EXECUTIVE_KPIS, etc.)
│   ├── 06_data_quality_checks.sql # Post-load integrity audits
│   └── 07_verification.sql   # Table counts & KPI parity verification
├── tests/
│   ├── test_cleaning.py      # Standardization & quarantine tests
│   └── test_sla_calculations.py # Boundary, edge-case & 20-ticket manual validation
├── powerbi/
│   ├── DAX_Measures.dax      # Complete DAX measure library for all 4 pages
│   ├── power_query_m_scripts.pq # Ready-to-use Power Query M imports
│   ├── helpdesk_theme.json   # Custom Power BI executive theme
│   ├── Power_BI_Build_Guide.md  # Step-by-step 4-page dashboard assembly guide
│   └── screenshots/          # Target folder for Power BI Desktop page captures
├── docs/                     # Architecture, ER/Star Schema, Dictionary, Insights, Demo Script
├── docker-compose.yml        # Local Oracle Database Free 23ai container definition
├── pyproject.toml            # Pytest configuration
├── requirements.txt          # Python dependencies
└── README.md
```

---

## 7. Quick Start

### Python Pipeline & Tests
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python -m src.generate_data
python -m src.clean_transform
python -m src.generate_kpis
python -m src.generate_charts
pytest -v
```

### Oracle Database Free (Docker + SQL)
```powershell
copy .env.example .env
# Edit .env with your local passwords, ensure Docker Desktop is running, then:
docker compose up -d
python -m src.load_oracle
```

---

## 8. Documentation Index

* [Architecture & Methodology](docs/architecture.md)
* [ER & Star-Schema Diagram](docs/er_diagram.md)
* [Data Dictionary](docs/data_dictionary.md)
* [SLA Calculation Rules](docs/sla_rules.md)
* [Data Quality Report](docs/data_quality_report.md)
* [Insights, Limitations & Future Enhancements](docs/insights.md)
* [Full Setup Guide](docs/setup_guide.md)
* [College Project Demo Script](docs/demo_script.md)
* [Power BI Build Guide](powerbi/Power_BI_Build_Guide.md)
