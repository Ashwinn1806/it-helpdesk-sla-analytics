# Power BI Desktop Build Guide (`helpdesk_sla.pbix`)

Follow these exact steps in **Power BI Desktop** (already installed on your system) to build the 4-page dashboard using the verified star-schema CSVs in `data/processed/` (or directly from Oracle Database if configured).

---

## 1. Connect Data & Import Theme

1. Open **Power BI Desktop**.
2. Go to **View → Themes → Browse for themes** and select [`powerbi/helpdesk_theme.json`](helpdesk_theme.json).
3. Load the tables from `data/processed/`:
   - Option A (**Recommended CSV fallback**): Use **Get Data → Text/CSV** (or paste the queries in [`powerbi/power_query_m_scripts.pq`](power_query_m_scripts.pq) after creating a `ProjectRoot` parameter) for:
     - `fact_tickets.csv`
     - `dim_priority.csv`
     - `dim_sla_policy.csv`
     - `dim_category.csv`
     - `dim_team.csv`
     - `dim_date.csv`
     - `data_quality_summary.csv`
     - `quarantined_tickets.csv`
   - Option B (**Live Oracle Connection**, once Docker Oracle + ODAC are active): **Get Data → Database → Oracle database** → Server `localhost:1521/FREEPDB1`, import `FACT_TICKETS` and `DIM_*` tables.

---

## 2. Configure Star-Schema Model Relationships

In **Model View**, verify these **1-to-Many (`1:*`) single-direction** relationships:
- `dim_date[date_key]` → `fact_tickets[date_key]` (Mark `dim_date` as Date Table using `full_date`)
- `dim_priority[priority_id]` → `fact_tickets[priority_id]`
- `dim_sla_policy[sla_policy_id]` → `fact_tickets[sla_policy_id]`
- `dim_category[category_id]` → `fact_tickets[category_id]`
- `dim_team[team_id]` → `fact_tickets[team_id]`

Sort `dim_date[month_name]` by `dim_date[month_num]`, and `dim_priority[priority_name]` by `dim_priority[severity_rank]`.

---

## 3. Add DAX Measures

Create a dedicated `_Measures` table (**Home → Enter Data** → name `_Measures`) and paste the measures from [`powerbi/DAX_Measures.dax`](DAX_Measures.dax). Format percentage measures (`SLA Compliance %`, `SLA Breach %`, `Reopen Rate %`) as `0.00%` and hour metrics to `0.00`.

---

## 4. Build the 4 Dashboard Pages

### Global Slicers (Sync across Pages 1, 2, and 3)
Place along the top/left filter rail and sync via **View → Sync slicers**:
- **Date Range** (`dim_date[full_date]`, Between slicer)
- **Priority** (`dim_priority[priority_name]`, Dropdown/Tile)
- **Category** (`dim_category[category_name]`, Dropdown)
- **Assigned Team** (`dim_team[team_name]`, Dropdown)

### Page 1: Executive Overview
* **Top KPI Cards (5 cards):** `Total Tickets`, `Average Resolution Time (Hrs)`, `SLA Compliance %`, `SLA Breach %`, `Open Tickets`
* **Visual 1 (Line & Clustered Column Chart):** Monthly Ticket Volume (`Total Tickets` bars) vs `SLA Compliance %` (line) by `dim_date[year_month]` — enable **Drill-down** (`year_num` → `quarter_num` → `year_month` → `full_date`).
* **Visual 2 (Horizontal Bar Chart):** `Total Tickets` & `SLA Compliance %` by `dim_team[team_name]`
* **Visual 3 (Donut Chart):** Ticket Split by `fact_tickets[sla_status]` (`Met`, `Breached`, `Open - Overdue`, `Open - Within SLA`)

### Page 2: SLA Performance
* **Top KPI Cards:** `SLA Met Count`, `SLA Breached Count`, `Weekend SLA Compliance %`, `Weekday SLA Compliance %`, `Average Open Ticket Age (Hrs)`
* **Visual 1 (Clustered Bar Chart):** `SLA Compliance %` vs `SLA Target (Hrs)` & `Average Resolution Time (Hrs)` by `dim_priority[priority_name]`
* **Visual 2 (100% Stacked Bar Chart):** `SLA Met Count` vs `SLA Breached Count` by `dim_priority[priority_name]` and `dim_category[category_name]` (Drill-down from Category → `fact_tickets[subcategory]`)
* **Visual 3 (Column Chart / Histogram):** Resolution Time Distribution by creating a `Resolution Bucket` calculated column (`0-4h`, `4-8h`, `8-24h`, `24-72h`, `>72h`)
* **Visual 4 (Line Chart):** `SLA Compliance %` and `SLA Breach %` trend over `dim_date[year_month]`

### Page 3: Ticket Analysis
* **Visual 1 (Clustered Bar Chart):** `Total Tickets` by `dim_category[category_name]` (enable **Drill-down** to `fact_tickets[subcategory]`)
* **Visual 2 (Funnel or Bar Chart):** `Total Tickets` by `dim_priority[priority_name]`
* **Visual 3 (Bar Chart):** `Total Tickets` & `Open Tickets` by `dim_team[team_name]`
* **Visual 4 (Donut / Treemap):** Ticket Status Distribution (`fact_tickets[ticket_status]`)
* **Visual 5 (Table / Matrix):** Technician Workload (`fact_tickets[assigned_technician]`, `Total Tickets`, `Resolved Tickets`, `Open Tickets`, `Average Resolution Time (Hrs)`, `SLA Compliance %`)
* **Drill-Through Page (`Ticket Detail`):** Add `fact_tickets[ticket_id]` or `dim_team[team_name]` as a **Drill-through filter** to inspect individual ticket timestamps, reopen count, and CSAT.

### Page 4: Data Quality
* **Top KPI Cards:** `DQ Total Raw Records`, `DQ Quarantined Records`, `DQ Duplicate Tickets`, `DQ Invalid Timestamps`, `DQ Negative Intervals`
* **Visual 1 (Horizontal Bar Chart):** `data_quality_summary[record_count]` by `data_quality_summary[metric_name]`, colored by `severity`
* **Visual 2 (KPI Cards / Stacked Bar):** Operational & Imputed Flags in clean table (`DQ Missing Categories (Imputed)`, `DQ Missing Priorities (Defaulted)`, `DQ Closed Missing Resolution TS`, `Reopened Tickets`, `Open Tickets`)
* **Visual 3 (Detail Table):** `quarantined_tickets` showing `ticket_id`, `quarantine_reason`, `created_timestamp`, `resolved_timestamp`, `ticket_status`

---

## 5. Save & Export Screenshots

1. Save the file as `powerbi/helpdesk_sla.pbix`.
2. Capture 16:9 screenshots of each of the 4 pages and save them in `powerbi/screenshots/` as:
   - `page1_executive_overview.png`
   - `page2_sla_performance.png`
   - `page3_ticket_analysis.png`
   - `page4_data_quality.png`
