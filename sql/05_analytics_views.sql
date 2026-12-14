-- =============================================================================
-- 05_analytics_views.sql
-- Reusable Reporting Views for Oracle SQL & Power BI
-- =============================================================================

CREATE OR REPLACE VIEW VW_EXECUTIVE_KPIS AS
SELECT
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN is_resolved = 0 THEN 1 ELSE 0 END) AS open_tickets,
    SUM(CASE WHEN sla_status = 'Open - Overdue' THEN 1 ELSE 0 END) AS overdue_open_tickets,
    SUM(CASE WHEN is_reopened = 1 THEN 1 ELSE 0 END) AS reopened_tickets,
    ROUND(AVG(CASE WHEN is_resolved = 1 THEN resolution_time_hours END), 2) AS avg_resolution_hours,
    ROUND(AVG(CASE WHEN is_resolved = 0 THEN ticket_age_hours END), 2) AS avg_open_ticket_age_hours,
    SUM(CASE WHEN sla_status = 'Met' THEN 1 ELSE 0 END) AS sla_met_count,
    SUM(CASE WHEN sla_status = 'Breached' THEN 1 ELSE 0 END) AS sla_breached_count,
    ROUND(
        SUM(CASE WHEN sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct,
    ROUND(
        SUM(CASE WHEN sla_status = 'Breached' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_breach_pct,
    ROUND(AVG(customer_satisfaction_rating), 2) AS avg_csat
FROM FACT_TICKETS;

CREATE OR REPLACE VIEW VW_SLA_BY_PRIORITY AS
SELECT
    p.priority_id,
    p.priority_name,
    sp.resolution_target_hours AS sla_target_hours,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN f.is_resolved = 0 THEN 1 ELSE 0 END) AS open_tickets,
    ROUND(AVG(CASE WHEN f.is_resolved = 1 THEN f.resolution_time_hours END), 2) AS avg_resolution_hours,
    SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) AS sla_met_count,
    SUM(CASE WHEN f.sla_status = 'Breached' THEN 1 ELSE 0 END) AS sla_breached_count,
    ROUND(
        SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM FACT_TICKETS f
JOIN DIM_PRIORITY p ON f.priority_id = p.priority_id
JOIN DIM_SLA_POLICY sp ON f.sla_policy_id = sp.sla_policy_id
GROUP BY p.priority_id, p.priority_name, sp.resolution_target_hours;

CREATE OR REPLACE VIEW VW_SLA_BY_CATEGORY AS
SELECT
    c.category_name,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN f.is_resolved = 0 THEN 1 ELSE 0 END) AS open_tickets,
    ROUND(AVG(CASE WHEN f.is_resolved = 1 THEN f.resolution_time_hours END), 2) AS avg_resolution_hours,
    SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) AS sla_met_count,
    SUM(CASE WHEN f.sla_status = 'Breached' THEN 1 ELSE 0 END) AS sla_breached_count,
    ROUND(
        SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM FACT_TICKETS f
JOIN DIM_CATEGORY c ON f.category_id = c.category_id
GROUP BY c.category_name;

CREATE OR REPLACE VIEW VW_SLA_BY_TEAM AS
SELECT
    t.team_name,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN f.is_resolved = 0 THEN 1 ELSE 0 END) AS open_tickets,
    ROUND(AVG(CASE WHEN f.is_resolved = 1 THEN f.resolution_time_hours END), 2) AS avg_resolution_hours,
    ROUND(
        SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct,
    ROUND(AVG(f.customer_satisfaction_rating), 2) AS avg_csat
FROM FACT_TICKETS f
JOIN DIM_TEAM t ON f.team_id = t.team_id
GROUP BY t.team_name;

CREATE OR REPLACE VIEW VW_MONTHLY_TRENDS AS
SELECT
    d.year_month,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN f.is_resolved = 0 THEN 1 ELSE 0 END) AS open_tickets,
    ROUND(AVG(CASE WHEN f.is_resolved = 1 THEN f.resolution_time_hours END), 2) AS avg_resolution_hours,
    ROUND(
        SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM FACT_TICKETS f
JOIN DIM_DATE d ON f.date_key = d.date_key
GROUP BY d.year_month;

CREATE OR REPLACE VIEW VW_OPEN_TICKET_AGING AS
SELECT
    aging_bucket,
    COUNT(*) AS open_ticket_count,
    ROUND(AVG(ticket_age_hours), 2) AS avg_age_hours,
    SUM(CASE WHEN sla_status = 'Open - Overdue' THEN 1 ELSE 0 END) AS overdue_count
FROM FACT_TICKETS
WHERE is_resolved = 0
GROUP BY aging_bucket;

CREATE OR REPLACE VIEW VW_TECHNICIAN_WORKLOAD AS
SELECT
    t.team_name,
    f.assigned_technician,
    COUNT(*) AS total_assigned,
    SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_count,
    SUM(CASE WHEN f.is_resolved = 0 THEN 1 ELSE 0 END) AS open_backlog,
    ROUND(AVG(CASE WHEN f.is_resolved = 1 THEN f.resolution_time_hours END), 2) AS avg_resolution_hours,
    ROUND(
        SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM FACT_TICKETS f
JOIN DIM_TEAM t ON f.team_id = t.team_id
GROUP BY t.team_name, f.assigned_technician;
