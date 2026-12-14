-- =============================================================================
-- 04_analytics_queries.sql
-- Core Analytical Queries (Aggregations, CASE, Window Functions)
-- =============================================================================

-- 1. Executive KPI Summary (matches Python src/generate_kpis.py definitions)
SELECT
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN is_resolved = 0 THEN 1 ELSE 0 END) AS open_tickets,
    SUM(CASE WHEN sla_status = 'Open - Overdue' THEN 1 ELSE 0 END) AS overdue_open_tickets,
    SUM(CASE WHEN reopen_count > 0 THEN 1 ELSE 0 END) AS reopened_tickets,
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
    ) AS sla_breach_pct
FROM FACT_TICKETS;

-- 2. Priority-Wise SLA Performance & Share of Total Volume
SELECT
    p.priority_name,
    sp.resolution_target_hours AS sla_target_hours,
    COUNT(*) AS total_tickets,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_of_total_tickets,
    SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
    SUM(CASE WHEN f.is_resolved = 0 THEN 1 ELSE 0 END) AS open_tickets,
    ROUND(AVG(CASE WHEN f.is_resolved = 1 THEN f.resolution_time_hours END), 2) AS avg_resolution_hours,
    ROUND(
        SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM FACT_TICKETS f
JOIN DIM_PRIORITY p ON f.priority_id = p.priority_id
JOIN DIM_SLA_POLICY sp ON f.sla_policy_id = sp.sla_policy_id
GROUP BY p.priority_id, p.priority_name, sp.resolution_target_hours
ORDER BY p.priority_id;

-- 3. Category-Wise Ticket Volume & Breach Ranking (Window Function RANK)
SELECT
    c.category_name,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN f.sla_status = 'Breached' THEN 1 ELSE 0 END) AS breached_tickets,
    ROUND(AVG(CASE WHEN f.is_resolved = 1 THEN f.resolution_time_hours END), 2) AS avg_resolution_hours,
    ROUND(
        SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct,
    RANK() OVER (ORDER BY SUM(CASE WHEN f.sla_status = 'Breached' THEN 1 ELSE 0 END) DESC) AS breach_volume_rank
FROM FACT_TICKETS f
JOIN DIM_CATEGORY c ON f.category_id = c.category_id
GROUP BY c.category_name
ORDER BY breached_tickets DESC;

-- 4. Team-Wise Performance & CSAT Comparison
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
GROUP BY t.team_name
ORDER BY sla_compliance_pct DESC;

-- 5. Monthly Ticket Volume & Rolling 3-Month SLA Compliance Trend (LAG + Rolling AVG)
WITH monthly_stats AS (
    SELECT
        d.year_month,
        COUNT(*) AS total_tickets,
        SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
        ROUND(
            SUM(CASE WHEN f.sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
            / NULLIF(SUM(CASE WHEN f.is_resolved = 1 THEN 1 ELSE 0 END), 0),
            2
        ) AS sla_compliance_pct
    FROM FACT_TICKETS f
    JOIN DIM_DATE d ON f.date_key = d.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    total_tickets,
    LAG(total_tickets) OVER (ORDER BY year_month) AS prev_month_tickets,
    total_tickets - LAG(total_tickets) OVER (ORDER BY year_month) AS mom_ticket_change,
    sla_compliance_pct,
    ROUND(
        AVG(sla_compliance_pct) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),
        2
    ) AS rolling_3m_sla_pct
FROM monthly_stats
ORDER BY year_month;

-- 6. Weekend vs Weekday SLA Performance
SELECT
    CASE WHEN is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(*) AS total_tickets,
    ROUND(AVG(CASE WHEN is_resolved = 1 THEN resolution_time_hours END), 2) AS avg_resolution_hours,
    ROUND(
        SUM(CASE WHEN sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END), 0),
        2
    ) AS sla_compliance_pct
FROM FACT_TICKETS
GROUP BY is_weekend;
