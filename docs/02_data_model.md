# 2. Data model

![star schema](../images/star_schema.png)

**Why a star schema?** One row per ticket in the middle, small lookup tables around it. It keeps Power BI relationships simple (all one-to-many, single direction) and makes the SQL read naturally: *fact joined to the dimension you want to slice by.*

| Table | Grain | Rows | Notes |
|---|---|---|---|
| `fact_tickets` | one ticket | 5,200 | Holds the measures: `resolution_hrs`, `sla_breached`, `csat`, `open_age_hrs` |
| `dim_date` | one calendar day of 2025 | 365 | Month, quarter, weekday, `is_weekend` |
| `dim_priority` | one priority | 4 | Sort order and SLA target |
| `dim_category` | one category | 7 | Includes "Uncategorised" so missing labels are visible rather than lost |
| `dim_agent` | one agent | 12 | |

**Relationships:** `fact.created_date_key -> dim_date.date_key`, `fact.priority -> dim_priority.priority`, `fact.category -> dim_category.category`, `fact.agent_id -> dim_agent.agent_id`.

## Pipeline at a glance
```
01_generate_data.py -> raw CSV (dirty)
02_clean_data.py    -> clean CSV + star-schema CSVs + dq_log.csv
01_ddl.sql          -> Oracle tables
02_load.ctl         -> SQL*Loader into Oracle
03/04 .sql          -> queries, views, PL/SQL
03_verify.py        -> pandas == SQL, 20 tickets re-timed
Power BI            -> connects to the Oracle views (or the CSVs)
```
