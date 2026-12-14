# System Architecture & Methodology

## 1. End-to-End Pipeline Architecture

```mermaid
flowchart LR
    A["Raw Ticket CSV<br/>(5,370 records)<br/>data/raw/helpdesk_tickets_raw.csv"] --> B["Data Quality Audit & Quarantine<br/>src/data_quality.py"]
    B -->|185 defective rows| Q["Quarantined Records & DQ Summary<br/>data/processed/quarantined_tickets.csv<br/>data/processed/data_quality_summary.csv"]
    B -->|5,185 valid tickets| C["Standardization & SLA Engine<br/>src/clean_transform.py<br/>src/sla_calculations.py"]
    C --> D["Star-Schema CSV Exports<br/>fact_tickets.csv + 5 dim_*.csv"]
    D --> E["Python KPI & Chart Generator<br/>src/generate_kpis.py<br/>src/generate_charts.py"]
    D --> F["Oracle Database Loader<br/>src/load_oracle.py (Thin Mode)"]
    F --> G["Oracle SQL Warehouse & Views<br/>sql/01_schema.sql .. 07_verification.sql"]
    D --> H["Power BI Desktop Dashboard<br/>4 Pages + DAX Measures"]
    G -.->|Direct / Import Option| H
```

## 2. Project Methodology

1. **Synthetic Data Generation (`src/generate_data.py`):** Produces 5,250 unique tickets across 2025 plus 120 duplicate records (5,370 total) using a fixed random seed (`42`), incorporating real-world ITSM edge cases (reopens, open backlogs, weekend submissions, negative intervals, invalid timestamps, and missing fields).
2. **Data Quality Gate (`src/data_quality.py`):** Audits raw records before transformation, isolating duplicates, malformed timestamps, and negative intervals into `quarantined_tickets.csv` while imputing and flagging missing categories/priorities.
3. **SLA Computation (`src/sla_calculations.py`):** Evaluates calendar-hour resolution times for closed/resolved tickets (using the final resolution timestamp for reopened tickets) and tracks open ticket aging separately without assigning `0` resolution hours.
4. **Relational Star Schema (`sql/` + `src/load_oracle.py`):** Models tickets as a central `FACT_TICKETS` table linked to 5 dimension tables (`DIM_PRIORITY`, `DIM_SLA_POLICY`, `DIM_CATEGORY`, `DIM_TEAM`, `DIM_DATE`) with primary keys, foreign keys, check constraints, indexes, and reporting views.
5. **BI & Validation (`tests/` + `powerbi/`):** Automated `pytest` tests (including a 20-ticket manual validation matrix) ensure Python and SQL definitions match, while Power BI consumes the star schema for interactive reporting.
