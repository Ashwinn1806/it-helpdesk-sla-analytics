"""Load star-schema datasets into Oracle Database and verify KPI consistency."""

import pandas as pd
import oracledb

from src.config import DATA_PROCESSED_DIR, SQL_DIR, get_oracle_config


def get_connection() -> oracledb.Connection:
    """Create a Thin-mode Oracle DB connection using environment variables."""
    cfg = get_oracle_config()
    if not cfg["password"]:
        raise ValueError("ORACLE_PASSWORD is not set in environment / .env file.")
    dsn = f"{cfg['host']}:{cfg['port']}/{cfg['service']}"
    return oracledb.connect(user=cfg["user"], password=cfg["password"], dsn=dsn)


def execute_sql_script(cursor: oracledb.Cursor, sql_file) -> None:
    """Execute semicolon-separated SQL statements from a script file."""
    text = sql_file.read_text(encoding="utf-8")
    # Remove single-line SQL comments before splitting statements
    lines = [line for line in text.splitlines() if not line.strip().startswith("--")]
    cleaned = "\n".join(lines)
    for stmt in cleaned.split(";"):
        stmt = stmt.strip()
        if stmt:
            cursor.execute(stmt)


def _to_none(val):
    return None if pd.isna(val) else val


def load_all_tables(conn: oracledb.Connection) -> None:
    """Truncate and reload all dimension and fact tables in dependency order."""
    cur = conn.cursor()

    # Clear tables in reverse FK dependency order
    for tbl in ["FACT_TICKETS", "DIM_SLA_POLICY", "DIM_DATE", "DIM_TEAM", "DIM_CATEGORY", "DIM_PRIORITY"]:
        cur.execute(f"DELETE FROM {tbl}")

    dim_priority = pd.read_csv(DATA_PROCESSED_DIR / "dim_priority.csv")
    cur.executemany(
        "INSERT INTO DIM_PRIORITY (priority_id, priority_name, severity_rank) VALUES (:1, :2, :3)",
        [(int(r.priority_id), str(r.priority_name), int(r.severity_rank)) for r in dim_priority.itertuples()],
    )

    dim_sla = pd.read_csv(DATA_PROCESSED_DIR / "dim_sla_policy.csv")
    cur.executemany(
        """INSERT INTO DIM_SLA_POLICY
           (sla_policy_id, priority_id, priority_name, response_target_hours, resolution_target_hours, calendar_basis)
           VALUES (:1, :2, :3, :4, :5, :6)""",
        [
            (
                int(r.sla_policy_id),
                int(r.priority_id),
                str(r.priority_name),
                float(r.response_target_hours),
                float(r.resolution_target_hours),
                str(r.calendar_basis),
            )
            for r in dim_sla.itertuples()
        ],
    )

    dim_category = pd.read_csv(DATA_PROCESSED_DIR / "dim_category.csv")
    cur.executemany(
        "INSERT INTO DIM_CATEGORY (category_id, category_name) VALUES (:1, :2)",
        [(int(r.category_id), str(r.category_name)) for r in dim_category.itertuples()],
    )

    dim_team = pd.read_csv(DATA_PROCESSED_DIR / "dim_team.csv")
    cur.executemany(
        "INSERT INTO DIM_TEAM (team_id, team_name) VALUES (:1, :2)",
        [(int(r.team_id), str(r.team_name)) for r in dim_team.itertuples()],
    )

    dim_date = pd.read_csv(DATA_PROCESSED_DIR / "dim_date.csv")
    cur.executemany(
        """INSERT INTO DIM_DATE
           (date_key, full_date, year_num, quarter_num, month_num, month_name, year_month, day_of_week, is_weekend)
           VALUES (:1, TO_DATE(:2, 'YYYY-MM-DD'), :3, :4, :5, :6, :7, :8, :9)""",
        [
            (
                int(r.date_key),
                str(r.full_date),
                int(r.year_num),
                int(r.quarter_num),
                int(r.month_num),
                str(r.month_name),
                str(r.year_month),
                str(r.day_of_week),
                int(r.is_weekend),
            )
            for r in dim_date.itertuples()
        ],
    )

    fact = pd.read_csv(DATA_PROCESSED_DIR / "fact_tickets.csv")
    insert_fact = """
        INSERT INTO FACT_TICKETS (
            ticket_id, date_key, priority_id, sla_policy_id, category_id, team_id,
            created_timestamp, first_response_timestamp, resolved_timestamp,
            subcategory, assigned_technician, ticket_status, reopen_count,
            customer_satisfaction_rating, first_response_hours, resolution_time_hours,
            ticket_age_hours, sla_target_hours, sla_status, is_resolved,
            is_sla_met, is_sla_breached, aging_bucket, is_weekend, is_reopened,
            was_category_missing, was_priority_missing, missing_resolved_ts_flag
        ) VALUES (
            :1, :2, :3, :4, :5, :6,
            TO_TIMESTAMP(:7, 'YYYY-MM-DD HH24:MI:SS'),
            TO_TIMESTAMP(:8, 'YYYY-MM-DD HH24:MI:SS'),
            TO_TIMESTAMP(:9, 'YYYY-MM-DD HH24:MI:SS'),
            :10, :11, :12, :13,
            :14, :15, :16,
            :17, :18, :19, :20,
            :21, :22, :23, :24, :25,
            :26, :27, :28
        )
    """

    rows = []
    for r in fact.itertuples(index=False):
        rows.append(
            (
                str(r.ticket_id),
                int(r.date_key),
                int(r.priority_id),
                int(r.sla_policy_id),
                int(r.category_id),
                int(r.team_id),
                _to_none(r.created_timestamp),
                _to_none(r.first_response_timestamp),
                _to_none(r.resolved_timestamp),
                str(r.subcategory),
                str(r.assigned_technician),
                str(r.ticket_status),
                int(r.reopen_count),
                _to_none(r.customer_satisfaction_rating),
                _to_none(r.first_response_hours),
                _to_none(r.resolution_time_hours),
                _to_none(r.ticket_age_hours),
                float(r.sla_target_hours),
                str(r.sla_status),
                int(r.is_resolved),
                _to_none(r.is_sla_met),
                _to_none(r.is_sla_breached),
                str(r.aging_bucket),
                int(r.is_weekend),
                int(r.is_reopened),
                int(r.was_category_missing),
                int(r.was_priority_missing),
                int(r.missing_resolved_ts_flag),
            )
        )

    cur.executemany(insert_fact, rows, batcherrors=False)
    conn.commit()
    print(f"Loaded {len(rows)} fact rows and 5 dimension tables into Oracle successfully.")


def main() -> None:
    conn = get_connection()
    try:
        cur = conn.cursor()
        # Run DDL if FACT_TICKETS does not exist yet
        cur.execute("SELECT COUNT(*) FROM user_tables WHERE table_name = 'FACT_TICKETS'")
        if cur.fetchone()[0] == 0:
            execute_sql_script(cur, SQL_DIR / "01_schema.sql")
            conn.commit()
            print("Created Oracle schema from sql/01_schema.sql")

        load_all_tables(conn)

        # Create analytical views
        execute_sql_script(cur, SQL_DIR / "05_analytics_views.sql")
        conn.commit()
        print("Created Oracle views from sql/05_analytics_views.sql")

        # Verify KPI parity
        cur.execute(
            """
            SELECT
                COUNT(*) AS total_tickets,
                SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END) AS resolved_tickets,
                SUM(CASE WHEN is_resolved = 0 THEN 1 ELSE 0 END) AS open_tickets,
                ROUND(AVG(CASE WHEN is_resolved = 1 THEN resolution_time_hours END), 2) AS avg_res_hours,
                ROUND(SUM(CASE WHEN sla_status = 'Met' THEN 1 ELSE 0 END) * 100.0 /
                      NULLIF(SUM(CASE WHEN is_resolved = 1 THEN 1 ELSE 0 END), 0), 2) AS sla_compliance_pct
            FROM FACT_TICKETS
            """
        )
        row = cur.fetchone()
        print(
            f"Oracle Verification -> Total: {row[0]}, Resolved: {row[1]}, Open: {row[2]}, "
            f"Avg Res Hrs: {row[3]}, SLA Compliance %: {row[4]}%"
        )
    finally:
        conn.close()


if __name__ == "__main__":
    main()
