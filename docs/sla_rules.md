# SLA Calculation Methodology & KPI Definitions

## 1. SLA Target Matrix (24×7 Calendar Hours)

| Priority | First-Response Target | Resolution SLA Target |
| :--- | :---: | :---: |
| `P1 - Critical` | 0.5 hours | **4 hours** |
| `P2 - High` | 1.0 hour | **8 hours** |
| `P3 - Medium` | 4.0 hours | **24 hours** |
| `P4 - Low` | 8.0 hours | **72 hours** |

## 2. Core Calculation Formulas

### Resolution Time (Calendar Hours)
Only calculated for tickets where `ticket_status IN ('Closed', 'Resolved')` **and** `resolved_timestamp >= created_timestamp`:

$$\text{Resolution Time (Hours)} = \frac{\text{resolved\_timestamp} - \text{created\_timestamp}}{3600}$$

* **Reopened Tickets:** Use the **final** `resolved_timestamp` (total end-to-end elapsed calendar hours remain accountable against SLA).
* **Unresolved Tickets:** `resolution_time_hours` is strictly `NULL` (never `0`!).

### Ticket Age (Unresolved Backlog Only)
Calculated against a deterministic reference snapshot (`2026-01-01 00:00:00`):

$$\text{Ticket Age (Hours)} = \frac{\text{reference\_timestamp} - \text{created\_timestamp}}{3600}$$

### SLA Classification Rules
* **Resolved (`is_resolved = 1`):**
  * `Met` if `resolution_time_hours <= sla_target_hours`
  * `Breached` if `resolution_time_hours > sla_target_hours`
* **Unresolved (`is_resolved = 0`):**
  * `Open - Overdue` if `ticket_age_hours > sla_target_hours`
  * `Open - Within SLA` if `ticket_age_hours <= sla_target_hours`

## 3. KPI Definitions (Consistent Across Python, Oracle SQL & DAX)

* **Total Tickets:** Count of clean unique tickets in `fact_tickets` (`5,185`).
* **Resolved Tickets:** Count where `is_resolved = 1` (`4,559`).
* **Open Tickets:** Count where `is_resolved = 0` (`626`).
* **Average Resolution Time (MTTR):** Mean of `resolution_time_hours` over resolved tickets (`23.06` hours).
* **SLA Compliance %:** $\frac{\text{Count of 'Met'}}{\text{Resolved Tickets}} \times 100$ (`81.03%`).
* **SLA Breach %:** $\frac{\text{Count of 'Breached'}}{\text{Resolved Tickets}} \times 100$ (`18.97%`).
