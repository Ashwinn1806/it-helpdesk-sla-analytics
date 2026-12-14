# Insights, Findings, Limitations & Future Enhancements

## 1. Key Operational Findings (from `data/processed/kpi_summary.json`)

* **Overall SLA Health:** Out of `5,185` clean tickets, `4,559` are resolved and `626` remain open. Overall SLA compliance is **81.03%** (`3,694` Met vs. `865` Breached, **18.97%** breach rate), with an average resolution time of **23.06 hours** (median **14.17 hours**) and average CSAT of **3.87 / 5.0**.
* **Critical Priority (`P1 - Critical`) Bottleneck:** `P1 - Critical` tickets have the lowest SLA compliance at **68.80%** (`236` Met, `107` Breached out of `343` resolved) and an average resolution time of **4.37 hours**—exceeding the strict **4.0-hour** target. In contrast, `P4 - Low` achieves **87.18%** compliance.
* **High-Volume Categories & Teams:** `Software` (`1,155` tickets, `80.94%` SLA) and `Access Management` (`904` tickets, `80.05%` SLA) generate nearly **40%** of all incoming volume, while `Email` shows the lowest category SLA compliance at **78.68%**. Across teams, `Database Administration` leads at **82.96%** compliance, whereas `IAM & Access Team` (`80.17%`) and `Service Desk L1` (`80.22%`, handling `1,754` tickets) carry the heaviest workload.
* **Reopen & Backlog Risk:** `684` tickets (`13.19%` of clean tickets) were reopened at least once, directly driving SLA breaches. Among the `626` open tickets, `624` are already past their SLA deadline (`Open - Overdue`) with an average age of `4,355.21` hours against the `2026-01-01` snapshot.
* **Monthly Seasonal Pattern:** Volume peaked in August (`477` tickets), July (`458`), April (`457`), October (`457`), and December (`457`). Compliance improved in September (`85.64%`) and October (`85.26%`) before dipping back to `79.85%` in December.

## 2. Limitations

1. **Synthetic Dataset:** Although modeled on realistic ITSM distributions and anomalies, ticket timestamps are synthetically generated (`seed=42`) rather than live enterprise ITSM exports.
2. **24×7 Calendar Hours Only:** SLA targets use continuous calendar hours rather than region-specific business hours, holidays, or `Pending User` SLA clock pauses.
3. **Static Aging Snapshot:** Open ticket age is computed relative to `2026-01-01 00:00:00` so results remain reproducible over time.

## 3. Future Enhancements

* Add **business-hours + holiday calendar** SLA mode alongside 24×7 calendar hours and support SLA clock pause during `Pending User` status.
* Build **predictive SLA breach alerts** using logistic regression or gradient boosting on early ticket features (priority, category, team queue depth, first-response delay).
* Automate **scheduled ETL ingestion** from live ITSM APIs (ServiceNow / Jira Service Management) into Oracle Database.
