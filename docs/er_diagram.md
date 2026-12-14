# Entity-Relationship & Star-Schema Diagram

## Star Schema (`Oracle Database` & `Power BI Semantic Model`)

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_TICKETS : "date_key"
    DIM_PRIORITY ||--o{ FACT_TICKETS : "priority_id"
    DIM_SLA_POLICY ||--o{ FACT_TICKETS : "sla_policy_id"
    DIM_PRIORITY ||--|| DIM_SLA_POLICY : "priority_id"
    DIM_CATEGORY ||--o{ FACT_TICKETS : "category_id"
    DIM_TEAM ||--o{ FACT_TICKETS : "team_id"

    FACT_TICKETS {
        VARCHAR2 ticket_id PK
        NUMBER date_key FK
        NUMBER priority_id FK
        NUMBER sla_policy_id FK
        NUMBER category_id FK
        NUMBER team_id FK
        TIMESTAMP created_timestamp
        TIMESTAMP first_response_timestamp
        TIMESTAMP resolved_timestamp
        VARCHAR2 subcategory
        VARCHAR2 assigned_technician
        VARCHAR2 ticket_status
        NUMBER reopen_count
        NUMBER customer_satisfaction_rating
        NUMBER first_response_hours
        NUMBER resolution_time_hours
        NUMBER ticket_age_hours
        NUMBER sla_target_hours
        VARCHAR2 sla_status
        NUMBER is_resolved
        NUMBER is_sla_met
        NUMBER is_sla_breached
        VARCHAR2 aging_bucket
        NUMBER is_weekend
        NUMBER is_reopened
    }

    DIM_PRIORITY {
        NUMBER priority_id PK
        VARCHAR2 priority_name
        NUMBER severity_rank
    }

    DIM_SLA_POLICY {
        NUMBER sla_policy_id PK
        NUMBER priority_id FK
        VARCHAR2 priority_name
        NUMBER response_target_hours
        NUMBER resolution_target_hours
        VARCHAR2 calendar_basis
    }

    DIM_CATEGORY {
        NUMBER category_id PK
        VARCHAR2 category_name
    }

    DIM_TEAM {
        NUMBER team_id PK
        VARCHAR2 team_name
    }

    DIM_DATE {
        NUMBER date_key PK
        DATE full_date
        NUMBER year_num
        NUMBER quarter_num
        NUMBER month_num
        VARCHAR2 month_name
        VARCHAR2 year_month
        VARCHAR2 day_of_week
        NUMBER is_weekend
    }
```
