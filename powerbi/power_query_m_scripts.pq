// ============================================================================
// Power Query (M) Scripts for Power BI Desktop
// Step 1: Create a Power BI Parameter named `ProjectRoot`
//         Example value: C:\Users\Ashwin Verma\Desktop\HCL Project
// Step 2: Paste each query below into Home -> Transform Data -> New Source -> Blank Query
// ============================================================================

// --- Query 1: fact_tickets ---
let
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\fact_tickets.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"ticket_id", type text},
        {"created_timestamp", type datetime},
        {"first_response_timestamp", type datetime},
        {"resolved_timestamp", type datetime},
        {"priority", type text},
        {"category", type text},
        {"subcategory", type text},
        {"assigned_team", type text},
        {"assigned_technician", type text},
        {"ticket_status", type text},
        {"reopen_count", Int64.Type},
        {"customer_satisfaction_rating", type number},
        {"sla_status", type text},
        {"was_category_missing", Int64.Type},
        {"was_priority_missing", Int64.Type},
        {"missing_resolved_ts_flag", Int64.Type},
        {"sla_target_hours", type number},
        {"response_sla_target_hours", type number},
        {"first_response_hours", type number},
        {"is_resolved", Int64.Type},
        {"resolution_time_hours", type number},
        {"ticket_age_hours", type number},
        {"is_sla_met", Int64.Type},
        {"is_sla_breached", Int64.Type},
        {"aging_bucket", type text},
        {"is_weekend", Int64.Type},
        {"is_reopened", Int64.Type},
        {"priority_id", Int64.Type},
        {"sla_policy_id", Int64.Type},
        {"category_id", Int64.Type},
        {"team_id", Int64.Type},
        {"date_key", Int64.Type}
    })
in
    Typed

// --- Query 2: dim_priority ---
let
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\dim_priority.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {{"priority_id", Int64.Type}, {"priority_name", type text}, {"severity_rank", Int64.Type}})
in
    Typed

// --- Query 3: dim_sla_policy ---
let
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\dim_sla_policy.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {{"sla_policy_id", Int64.Type}, {"priority_id", Int64.Type}, {"priority_name", type text}, {"response_target_hours", type number}, {"resolution_target_hours", type number}, {"calendar_basis", type text}})
in
    Typed

// --- Query 4: dim_category ---
let
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\dim_category.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {{"category_id", Int64.Type}, {"category_name", type text}})
in
    Typed

// --- Query 5: dim_team ---
let
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\dim_team.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {{"team_id", Int64.Type}, {"team_name", type text}})
in
    Typed

// --- Query 6: dim_date ---
let
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\dim_date.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {{"date_key", Int64.Type}, {"full_date", type date}, {"year_num", Int64.Type}, {"quarter_num", Int64.Type}, {"month_num", Int64.Type}, {"month_name", type text}, {"year_month", type text}, {"day_of_week", type text}, {"is_weekend", Int64.Type}})
in
    Typed

// --- Query 7: data_quality_summary ---
let
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\data_quality_summary.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {{"metric_name", type text}, {"issue_category", type text}, {"record_count", Int64.Type}, {"handling_action", type text}, {"severity", type text}, {"total_raw_records", Int64.Type}, {"pct_of_raw", type number}})
in
    Typed

// --- Query 8: quarantined_tickets ---
let
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\quarantined_tickets.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    PromotedHeaders
