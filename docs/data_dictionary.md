# Data Dictionary

## 1. `fact_tickets` (`data/processed/fact_tickets.csv` / `FACT_TICKETS`)

| Column Name | Data Type | Nullable | Description |
| :--- | :--- | :--- | :--- |
| `ticket_id` | `VARCHAR2(20)` | No (PK) | Unique IT incident identifier (e.g., `INC-00001`). |
| `date_key` | `NUMBER(8)` | No (FK) | `YYYYMMDD` foreign key to `DIM_DATE`. |
| `priority_id` | `NUMBER(2)` | No (FK) | Foreign key to `DIM_PRIORITY`. |
| `sla_policy_id` | `NUMBER(2)` | No (FK) | Foreign key to `DIM_SLA_POLICY`. |
| `category_id` | `NUMBER(4)` | No (FK) | Foreign key to `DIM_CATEGORY`. |
| `team_id` | `NUMBER(4)` | No (FK) | Foreign key to `DIM_TEAM`. |
| `created_timestamp` | `TIMESTAMP` | No | Date and time the ticket was logged. |
| `first_response_timestamp` | `TIMESTAMP` | Yes | Timestamp of initial technician response. |
| `resolved_timestamp` | `TIMESTAMP` | Yes | Final resolution timestamp (`NULL` for unresolved tickets). |
| `priority` | `VARCHAR2(30)` | No | Standardized priority (`P1 - Critical` through `P4 - Low`). |
| `category` | `VARCHAR2(50)` | No | Standardized IT domain (`Hardware`, `Software`, etc., or `Uncategorized`). |
| `subcategory` | `VARCHAR2(60)` | No | Specific issue type under the category. |
| `assigned_team` | `VARCHAR2(60)` | No | Support group owning the ticket. |
| `assigned_technician` | `VARCHAR2(80)` | No | Individual technician assigned to the ticket. |
| `ticket_status` | `VARCHAR2(30)` | No | Workflow status (`Closed`, `Resolved`, `Open`, `In Progress`, `Pending User`, `Reopened`). |
| `reopen_count` | `NUMBER(3)` | No | Number of times the ticket was reopened (`>= 0`). |
| `customer_satisfaction_rating` | `NUMBER(3,1)` | Yes | Post-resolution CSAT score (`1`–`5`, `NULL` if unrated/open). |
| `first_response_hours` | `NUMBER(10,2)` | Yes | Calendar hours between creation and first response. |
| `resolution_time_hours` | `NUMBER(10,2)` | Yes | Calendar hours from creation to final resolution (`NULL` when `is_resolved = 0`). |
| `ticket_age_hours` | `NUMBER(10,2)` | Yes | Calendar hours elapsed from creation to `2026-01-01 00:00:00` for open tickets (`NULL` when resolved). |
| `sla_target_hours` | `NUMBER(6,2)` | No | Contractual resolution target (`4`, `8`, `24`, or `72` hours). |
| `sla_status` | `VARCHAR2(25)` | No | `Met`, `Breached`, `Open - Overdue`, or `Open - Within SLA`. |
| `is_resolved` | `NUMBER(1)` | No | `1` if closed/resolved with valid timestamp, else `0`. |
| `is_sla_met` | `NUMBER(1)` | Yes | `1` if `Met`, `0` if `Breached`, `NULL` if unresolved. |
| `is_sla_breached` | `NUMBER(1)` | Yes | `1` if `Breached`, `0` if `Met`, `NULL` if unresolved. |
| `aging_bucket` | `VARCHAR2(20)` | No | `Resolved`, `0-24 Hours`, `24-72 Hours`, `3-7 Days`, or `> 7 Days`. |
| `is_weekend` | `NUMBER(1)` | No | `1` if created on Saturday/Sunday, else `0`. |
| `is_reopened` | `NUMBER(1)` | No | `1` if `reopen_count > 0`, else `0`. |
| `was_category_missing` | `NUMBER(1)` | No | Audit flag (`1` if category was missing in raw CSV). |
| `was_priority_missing` | `NUMBER(1)` | No | Audit flag (`1` if priority was missing in raw CSV). |
| `missing_resolved_ts_flag` | `NUMBER(1)` | No | Audit flag (`1` if status was Closed/Resolved but lacked a resolution timestamp). |

## 2. Dimension & Quality Tables

* **`dim_priority` (`4` rows):** `priority_id`, `priority_name`, `severity_rank`
* **`dim_sla_policy` (`4` rows):** `sla_policy_id`, `priority_id`, `priority_name`, `response_target_hours`, `resolution_target_hours`, `calendar_basis`
* **`dim_category` (`9` rows):** `category_id`, `category_name` (8 IT domains + `Uncategorized`)
* **`dim_team` (`7` rows):** `team_id`, `team_name`
* **`dim_date` (`365` rows):** `date_key`, `full_date`, `year_num`, `quarter_num`, `month_num`, `month_name`, `year_month`, `day_of_week`, `is_weekend`
* **`data_quality_summary` (`9` rows):** `metric_name`, `issue_category`, `record_count`, `handling_action`, `severity`, `total_raw_records`, `pct_of_raw`
* **`quarantined_tickets` (`185` rows):** All original raw columns plus `quarantine_reason`
