-- =============================================================================
-- 02_insert_data.sql
-- Loading Guide & Sample Seed Script for Oracle Database
-- =============================================================================
-- RECOMMENDED AUTOMATED LOAD (runs Thin-mode python-oracledb batch inserts):
--   python -m src.load_oracle
--
-- ALTERNATIVE MANUAL LOAD (Oracle SQL Developer / SQLcl):
--   1. Run sql/01_schema.sql to create all 6 star-schema tables.
--   2. Run sql/03_sla_policies.sql to seed DIM_PRIORITY and DIM_SLA_POLICY.
--   3. Import the CSV files from data/processed/ in this dependency order:
--        a) data/processed/dim_category.csv   -> DIM_CATEGORY
--        b) data/processed/dim_team.csv       -> DIM_TEAM
--        c) data/processed/dim_date.csv       -> DIM_DATE
--        d) data/processed/fact_tickets.csv   -> FACT_TICKETS
--      In SQLcl, you can run:
--        SET LOADFORMAT csv
--        LOAD DIM_CATEGORY data/processed/dim_category.csv
--        LOAD DIM_TEAM     data/processed/dim_team.csv
--        LOAD DIM_DATE     data/processed/dim_date.csv
--        LOAD FACT_TICKETS data/processed/fact_tickets.csv
--
-- SAMPLE SQL-ONLY TEST INSERT (for quick manual smoke test if needed):
-- Uncomment below only when testing without Python bulk load.
/*
INSERT INTO DIM_CATEGORY (category_id, category_name) VALUES (1, 'Hardware');
INSERT INTO DIM_TEAM (team_id, team_name) VALUES (1, 'Endpoint Engineering');
INSERT INTO DIM_DATE (date_key, full_date, year_num, quarter_num, month_num, month_name, year_month, day_of_week, is_weekend)
VALUES (20250101, DATE '2025-01-01', 2025, 1, 1, 'Jan', '2025-01', 'Wednesday', 0);
COMMIT;
*/
SELECT 'Refer to instructions above or execute: python -m src.load_oracle' AS load_instructions FROM DUAL;
