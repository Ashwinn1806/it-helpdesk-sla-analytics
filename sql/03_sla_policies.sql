-- =============================================================================
-- 03_sla_policies.sql
-- Idempotent SLA Target Policy Seeds (Calendar Hours)
-- =============================================================================

MERGE INTO DIM_PRIORITY dst
USING (
    SELECT 1 AS priority_id, 'P1 - Critical' AS priority_name, 1 AS severity_rank FROM DUAL UNION ALL
    SELECT 2, 'P2 - High',     2 FROM DUAL UNION ALL
    SELECT 3, 'P3 - Medium',   3 FROM DUAL UNION ALL
    SELECT 4, 'P4 - Low',      4 FROM DUAL
) src
ON (dst.priority_id = src.priority_id)
WHEN MATCHED THEN
    UPDATE SET dst.priority_name = src.priority_name,
               dst.severity_rank = src.severity_rank
WHEN NOT MATCHED THEN
    INSERT (priority_id, priority_name, severity_rank)
    VALUES (src.priority_id, src.priority_name, src.severity_rank);

MERGE INTO DIM_SLA_POLICY dst
USING (
    SELECT 1 AS sla_policy_id, 1 AS priority_id, 'P1 - Critical' AS priority_name, 0.50 AS response_target_hours, 4.00  AS resolution_target_hours FROM DUAL UNION ALL
    SELECT 2, 2, 'P2 - High',     1.00, 8.00  FROM DUAL UNION ALL
    SELECT 3, 3, 'P3 - Medium',   4.00, 24.00 FROM DUAL UNION ALL
    SELECT 4, 4, 'P4 - Low',      8.00, 72.00 FROM DUAL
) src
ON (dst.sla_policy_id = src.sla_policy_id)
WHEN MATCHED THEN
    UPDATE SET dst.priority_id             = src.priority_id,
               dst.priority_name           = src.priority_name,
               dst.response_target_hours   = src.response_target_hours,
               dst.resolution_target_hours = src.resolution_target_hours,
               dst.calendar_basis          = '24x7 Calendar Hours'
WHEN NOT MATCHED THEN
    INSERT (sla_policy_id, priority_id, priority_name, response_target_hours, resolution_target_hours, calendar_basis)
    VALUES (src.sla_policy_id, src.priority_id, src.priority_name, src.response_target_hours, src.resolution_target_hours, '24x7 Calendar Hours');

COMMIT;
