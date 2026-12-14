# Setup & Execution Guide

## 1. Prerequisites
* **Python 3.13+** (installed)
* **Git** (installed)
* **Docker Desktop** (for containerized Oracle Database Free — start Docker Desktop with WSL2 enabled)
* **Power BI Desktop** (installed on Windows)

---

## 2. Python Setup & Execution

From the project root:

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run end-to-end data pipeline
python -m src.generate_data
python -m src.clean_transform
python -m src.generate_kpis
python -m src.generate_charts

# 4. Run automated unit & 20-ticket validation tests
pytest -v
```

---

## 3. Oracle Database Free Setup (Docker + SQL)

1. Copy `.env.example` to `.env` and set strong local passwords (`.env` is excluded by `.gitignore`).
2. Start **Docker Desktop** and wait until the engine is ready.
3. Launch Oracle Database Free 23ai:
   ```powershell
   docker compose up -d
   ```
4. Wait ~60–90 seconds for healthcheck `healthy`, then run the Python loader (creates schema, inserts star-schema tables, builds views, verifies KPI parity):
   ```powershell
   python -m src.load_oracle
   ```
5. To execute analytical & verification queries directly inside SQL*Plus:
   ```powershell
   docker exec -it helpdesk-oracle-free sqlplus helpdesk_user/<YOUR_PASSWORD>@//localhost:1521/FREEPDB1
   ```
   Then run `@sql/04_analytics_queries.sql`, `@sql/06_data_quality_checks.sql`, and `@sql/07_verification.sql`.

---

## 4. Power BI Dashboard Setup

Follow [`powerbi/Power_BI_Build_Guide.md`](../powerbi/Power_BI_Build_Guide.md):
1. Open **Power BI Desktop** and import [`powerbi/helpdesk_theme.json`](../powerbi/helpdesk_theme.json).
2. Load the CSVs from `data/processed/` (using [`powerbi/power_query_m_scripts.pq`](../powerbi/power_query_m_scripts.pq)) or connect to Oracle (`localhost:1521/FREEPDB1`).
3. Paste the DAX measures from [`powerbi/DAX_Measures.dax`](../powerbi/DAX_Measures.dax).
4. Build the 4 pages (`Executive Overview`, `SLA Performance`, `Ticket Analysis`, `Data Quality`), save as `powerbi/helpdesk_sla.pbix`, and save page screenshots into `powerbi/screenshots/`.
