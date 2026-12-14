-- =============================================================================
-- 06_data_quality_checks.sql
-- Post-Load Data Integrity & Business Rule Audits
-- =============================================================================

-- 1. Check for duplicate Ticket IDs (Expected: 0)
SELECT COUNT(*) AS duplicate_ticket_ids
FROM (
    SELECT ticket_id
    FROM FACT_TICKETS
    GROUP BY ticket_id
    HAVING COUNT(*) > 1
);

-- 2. Check for negative resolution or response times (Expected: 0)
SELECT
    SUM(CASE WHEN resolution_time_hours < 0 THEN 1 ELSE 0 END) AS negative_resolution_rows,
    SUM(CASE WHEN first_response_hours < 0 THEN 1 ELSE 0 END) AS negative_response_rows
FROM FACT_TICKETS;

-- 3. Verify unresolved tickets do NOT have zero or populated resolution_time_hours (Expected: 0)
SELECT COUNT(*) AS invalid_unresolved_res_time
FROM FACT_TICKETS
WHERE is_resolved = 0
  AND resolution_time_hours IS NOT NULL;

-- 4. Verify resolved tickets always have non-null resolution_time_hours (Expected: 0)
SELECT COUNT(*) AS missing_resolved_res_time
FROM FACT_TICKETS
WHERE is_resolved = 1
  AND resolution_time_hours IS NULL;

-- 5. Count imputed / flagged quality records retained in FACT_TICKETS
SELECT
    SUM(was_category_missing)     AS imputed_missing_categories,
    SUM(was_priority_missing)     AS defaulted_missing_priorities,
    SUM(missing_resolved_ts_flag) AS closed_without_resolved_ts,
    SUM(is_reopened)              AS reopened_tickets,
    SUM(CASE WHEN is_resolved = 0 THEN 1 ELSE 0 END) AS unresolved_tickets
FROM FACT_TICKETS;
