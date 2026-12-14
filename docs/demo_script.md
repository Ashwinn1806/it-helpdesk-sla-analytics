# College Project Demonstration Script (5–7 Minutes)

## 1. Opening & Problem Statement (1 minute)
> "Good morning/afternoon. My project is **IT Help-Desk Ticket Analysis & SLA Analytics**. IT operations teams handle thousands of incidents across hardware, software, network, and security. Raw ticket exports often contain duplicates, missing priorities, negative timestamps, and open tickets mixed with closed ones—causing inaccurate MTTR and SLA reports. I built an end-to-end Python, Oracle SQL, and Power BI pipeline to clean this data, enforce strict SLA logic, and deliver actionable dashboards."

## 2. Python ETL & Edge-Case Handling (1.5 minutes)
* Show `src/generate_data.py` and `data/raw/helpdesk_tickets_raw.csv` (`5,370` records).
* Explain `src/data_quality.py`: how `185` defective records (120 duplicates, 31 invalid timestamps, 36 negative intervals) are quarantined into `quarantined_tickets.csv` instead of distorting KPIs.
* Explain `src/sla_calculations.py`:
  * Calendar-hour targets (`P1: 4h`, `P2: 8h`, `P3: 24h`, `P4: 72h`).
  * Reopened tickets use their **final** resolution timestamp.
  * Unresolved tickets (`626`) keep `NULL` resolution time and are tracked separately via `ticket_age_hours`.
* Run `pytest -v` live to show **6/6 automated tests passing**, including the **20-ticket manual validation**.

## 3. Oracle SQL Star Schema (1.5 minutes)
* Show `docs/er_diagram.md` and `sql/01_schema.sql`: `FACT_TICKETS` connected to `DIM_PRIORITY`, `DIM_SLA_POLICY`, `DIM_CATEGORY`, `DIM_TEAM`, and `DIM_DATE` with constraints and indexes.
* Show `sql/04_analytics_queries.sql` and `sql/05_analytics_views.sql` highlighting `CASE` aggregations and window functions (`RANK()`, `LAG()`, rolling 3-month `AVG()`).

## 4. Dashboard Walkthrough & Insights (1.5 minutes)
* Open Power BI Desktop (or `docs/figures/` charts) and walk through the 4 pages:
  1. **Executive Overview:** `5,185` clean tickets, `81.03%` SLA compliance, `23.06h` avg resolution time.
  2. **SLA Performance:** Highlight that **`P1 - Critical` has the highest breach rate (`31.20%`, avg `4.37h` vs `4h` target)**.
  3. **Ticket Analysis:** `Service Desk L1` (`1,754` tickets) and `Software`/`Access Management` dominate ticket volume.
  4. **Data Quality:** Full transparency on quarantined rows, imputed categories (`60`), and `684` reopened tickets.

## 5. Common Viva Questions & Crisp Answers
* **Q: Why not replace missing resolution times with 0?**
  * *A:* Setting unresolved tickets to `0` artificially lowers average resolution time and falsely counts open tickets as meeting SLA. Keeping them `NULL` and measuring `ticket_age_hours` keeps backlog visible.
* **Q: Why use a Star Schema instead of one flat table?**
  * *A:* Separating `FACT_TICKETS` from `DIM_DATE`, `DIM_PRIORITY`, `DIM_CATEGORY`, `DIM_TEAM`, and `DIM_SLA_POLICY` eliminates redundancy, enforces referential integrity in Oracle, and optimizes DAX slicing in Power BI.
* **Q: How did you verify Python and SQL match?**
  * *A:* Both `src/generate_kpis.py` and `sql/05_analytics_views.sql` (`VW_EXECUTIVE_KPIS`) apply identical denominator logic (`SUM(is_resolved = 1)`), verified in `sql/07_verification.sql` and `tests/test_sla_calculations.py`.
