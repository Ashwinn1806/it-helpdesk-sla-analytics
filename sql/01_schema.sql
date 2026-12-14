-- =============================================================================
-- 01_schema.sql
-- Star-Schema DDL for IT Help-Desk Ticket Analysis & SLA Analytics (Oracle SQL)
-- =============================================================================

-- Dimension: Priority
CREATE TABLE DIM_PRIORITY (
    priority_id    NUMBER(2)     NOT NULL,
    priority_name  VARCHAR2(30)  NOT NULL,
    severity_rank  NUMBER(2)     NOT NULL,
    CONSTRAINT pk_dim_priority PRIMARY KEY (priority_id),
    CONSTRAINT uq_dim_priority_name UNIQUE (priority_name)
);

-- Dimension: SLA Policy
CREATE TABLE DIM_SLA_POLICY (
    sla_policy_id            NUMBER(2)     NOT NULL,
    priority_id              NUMBER(2)     NOT NULL,
    priority_name            VARCHAR2(30)  NOT NULL,
    response_target_hours    NUMBER(6, 2)  NOT NULL,
    resolution_target_hours  NUMBER(6, 2)  NOT NULL,
    calendar_basis           VARCHAR2(40)  DEFAULT '24x7 Calendar Hours' NOT NULL,
    CONSTRAINT pk_dim_sla_policy PRIMARY KEY (sla_policy_id),
    CONSTRAINT fk_sla_policy_priority FOREIGN KEY (priority_id) REFERENCES DIM_PRIORITY (priority_id),
    CONSTRAINT chk_sla_targets_pos CHECK (response_target_hours > 0 AND resolution_target_hours > 0)
);

-- Dimension: Category
CREATE TABLE DIM_CATEGORY (
    category_id    NUMBER(4)     NOT NULL,
    category_name  VARCHAR2(50)  NOT NULL,
    CONSTRAINT pk_dim_category PRIMARY KEY (category_id),
    CONSTRAINT uq_dim_category_name UNIQUE (category_name)
);

-- Dimension: Assigned Team
CREATE TABLE DIM_TEAM (
    team_id    NUMBER(4)     NOT NULL,
    team_name  VARCHAR2(60)  NOT NULL,
    CONSTRAINT pk_dim_team PRIMARY KEY (team_id),
    CONSTRAINT uq_dim_team_name UNIQUE (team_name)
);

-- Dimension: Date
CREATE TABLE DIM_DATE (
    date_key     NUMBER(8)     NOT NULL,
    full_date    DATE          NOT NULL,
    year_num     NUMBER(4)     NOT NULL,
    quarter_num  NUMBER(1)     NOT NULL,
    month_num    NUMBER(2)     NOT NULL,
    month_name   VARCHAR2(10)  NOT NULL,
    year_month   VARCHAR2(7)   NOT NULL,
    day_of_week  VARCHAR2(15)  NOT NULL,
    is_weekend   NUMBER(1)     NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT chk_dim_date_weekend CHECK (is_weekend IN (0, 1))
);

-- Fact Table: IT Help-Desk Tickets
CREATE TABLE FACT_TICKETS (
    ticket_id                    VARCHAR2(20)   NOT NULL,
    date_key                     NUMBER(8)      NOT NULL,
    priority_id                  NUMBER(2)      NOT NULL,
    sla_policy_id                NUMBER(2)      NOT NULL,
    category_id                  NUMBER(4)      NOT NULL,
    team_id                      NUMBER(4)      NOT NULL,
    created_timestamp            TIMESTAMP      NOT NULL,
    first_response_timestamp     TIMESTAMP,
    resolved_timestamp           TIMESTAMP,
    subcategory                  VARCHAR2(60)   NOT NULL,
    assigned_technician          VARCHAR2(80)   NOT NULL,
    ticket_status                VARCHAR2(30)   NOT NULL,
    reopen_count                 NUMBER(3)      DEFAULT 0 NOT NULL,
    customer_satisfaction_rating NUMBER(3, 1),
    first_response_hours         NUMBER(10, 2),
    resolution_time_hours        NUMBER(10, 2),
    ticket_age_hours             NUMBER(10, 2),
    sla_target_hours             NUMBER(6, 2)   NOT NULL,
    sla_status                   VARCHAR2(25)   NOT NULL,
    is_resolved                  NUMBER(1)      NOT NULL,
    is_sla_met                   NUMBER(1),
    is_sla_breached              NUMBER(1),
    aging_bucket                 VARCHAR2(20)   NOT NULL,
    is_weekend                   NUMBER(1)      NOT NULL,
    is_reopened                  NUMBER(1)      NOT NULL,
    was_category_missing         NUMBER(1)      DEFAULT 0 NOT NULL,
    was_priority_missing         NUMBER(1)      DEFAULT 0 NOT NULL,
    missing_resolved_ts_flag     NUMBER(1)      DEFAULT 0 NOT NULL,
    CONSTRAINT pk_fact_tickets PRIMARY KEY (ticket_id),
    CONSTRAINT fk_fact_date     FOREIGN KEY (date_key)      REFERENCES DIM_DATE (date_key),
    CONSTRAINT fk_fact_priority FOREIGN KEY (priority_id)   REFERENCES DIM_PRIORITY (priority_id),
    CONSTRAINT fk_fact_sla      FOREIGN KEY (sla_policy_id) REFERENCES DIM_SLA_POLICY (sla_policy_id),
    CONSTRAINT fk_fact_category FOREIGN KEY (category_id)   REFERENCES DIM_CATEGORY (category_id),
    CONSTRAINT fk_fact_team     FOREIGN KEY (team_id)       REFERENCES DIM_TEAM (team_id),
    CONSTRAINT chk_reopen_nonneg CHECK (reopen_count >= 0),
    CONSTRAINT chk_csat_range    CHECK (customer_satisfaction_rating IS NULL OR customer_satisfaction_rating BETWEEN 1 AND 5),
    CONSTRAINT chk_is_resolved   CHECK (is_resolved IN (0, 1)),
    CONSTRAINT chk_is_weekend    CHECK (is_weekend IN (0, 1)),
    CONSTRAINT chk_is_reopened   CHECK (is_reopened IN (0, 1)),
    CONSTRAINT chk_res_nonneg    CHECK (resolution_time_hours IS NULL OR resolution_time_hours >= 0),
    CONSTRAINT chk_sla_status    CHECK (sla_status IN ('Met', 'Breached', 'Open - Overdue', 'Open - Within SLA'))
);

-- Indexes for analytical query and Power BI DirectQuery performance
CREATE INDEX idx_fact_date       ON FACT_TICKETS (date_key);
CREATE INDEX idx_fact_priority   ON FACT_TICKETS (priority_id);
CREATE INDEX idx_fact_category   ON FACT_TICKETS (category_id);
CREATE INDEX idx_fact_team       ON FACT_TICKETS (team_id);
CREATE INDEX idx_fact_sla_status ON FACT_TICKETS (sla_status, is_resolved);
