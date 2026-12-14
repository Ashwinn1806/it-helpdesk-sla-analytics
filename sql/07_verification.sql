-- =============================================================================
-- 07_verification.sql
-- Row Count Verification & KPI Parity Check
-- =============================================================================

SELECT 'DIM_PRIORITY'   AS table_name, COUNT(*) AS row_count FROM DIM_PRIORITY   UNION ALL
SELECT 'DIM_SLA_POLICY' AS table_name, COUNT(*) AS row_count FROM DIM_SLA_POLICY UNION ALL
SELECT 'DIM_CATEGORY'   AS table_name, COUNT(*) AS row_count FROM DIM_CATEGORY   UNION ALL
SELECT 'DIM_TEAM'       AS table_name, COUNT(*) AS row_count FROM DIM_TEAM       UNION ALL
SELECT 'DIM_DATE'       AS table_name, COUNT(*) AS row_count FROM DIM_DATE       UNION ALL
SELECT 'FACT_TICKETS'   AS table_name, COUNT(*) AS row_count FROM FACT_TICKETS;

-- Executive KPI verification from reporting view
SELECT * FROM VW_EXECUTIVE_KPIS;

-- Priority-wise SLA verification from reporting view
SELECT * FROM VW_SLA_BY_PRIORITY ORDER BY priority_id;
