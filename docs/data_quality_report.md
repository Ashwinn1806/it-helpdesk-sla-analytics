# Data Quality Report

## 1. Executive Audit Summary

* **Raw Records Ingested (`data/raw/helpdesk_tickets_raw.csv`):** `5,370`
* **Quarantined Records (`data/processed/quarantined_tickets.csv`):** `185` (`3.45%`)
* **Clean Analytical Tickets (`data/processed/fact_tickets.csv`):** `5,185` (`96.55%`)

## 2. Issue Breakdown (`data/processed/data_quality_summary.csv`)

| Metric Name | Issue Category | Record Count | % of Raw | Handling Action | Severity |
| :--- | :--- | ---: | ---: | :--- | :--- |
| Duplicate Tickets | Completeness & Uniqueness | 120 | 2.23% | Quarantined (kept first occurrence) | High |
| Invalid Created Timestamps | Validity | 15 | 0.28% | Quarantined from SLA calculations | High |
| Invalid Resolved Timestamps | Validity | 16 | 0.30% | Quarantined from SLA calculations | High |
| Negative Time Intervals | Consistency | 36 | 0.67% | Quarantined to protect average MTTR | High |
| Missing Categories | Completeness | 60 | 1.12% | Imputed as `'Uncategorized'` and flagged | Medium |
| Missing Priorities | Completeness | 52 | 0.97% | Defaulted to `'P3 - Medium'` and flagged | Medium |
| Missing Resolution TS (Closed/Resolved) | Consistency | 43 | 0.80% | Treated as unresolved (`NULL` resolution time) | Medium |
| Reopened Tickets | Operational Quality | 684 | 12.74% | Retained using final resolution timestamp | Info |
| Unresolved / Open Tickets | Operational State | 626 | 11.66% | Excluded from MTTR; tracked via ticket age | Info |

## 3. Why Quarantining Matters

1. **Protecting MTTR Accuracy:** Negative time intervals (`resolved_timestamp < created_timestamp`) would artificially deflate average resolution times if not isolated.
2. **Preventing Zero-Inflation:** Unresolved tickets and tickets marked `Closed`/`Resolved` without a valid resolution timestamp (`43` records) are never assigned `0` resolution hours; they are separated into `ticket_age_hours`.
3. **Full Auditability:** Every excluded row is preserved in `quarantined_tickets.csv` with its `quarantine_reason`, and every imputed/defaulted row carries audit flags (`was_category_missing`, `was_priority_missing`, `missing_resolved_ts_flag`) for Power BI Page 4.
