# 5. Power BI build guide (about 45 minutes)

A `.pbix` file can only be saved from Power BI Desktop, so it isn't included. Everything you need to build it is, and `dashboard/helpdesk_dashboard.html` shows the target layout.

## Step 1 - Connect
Either **Oracle** (Get data > Oracle database, server `localhost/XEPDB1`, choose the four `vw_` views and `fact_tickets` + dimensions) or, to start quickly, **Text/CSV** from `data/clean/` (`fact_tickets.csv`, `dim_*.csv`). Set `created_at`/`closed_at` to Date/Time and `date` to Date.

## Step 2 - Model
Mark `dim_date` as the date table. Create one-to-many, single-direction relationships:
`dim_date[date_key] -> fact[created_date_key]`, `dim_priority[priority] -> fact[priority]`, `dim_category[category] -> fact[category]`, `dim_agent[agent_id] -> fact[agent_id]`.
Sort `month_name` by `month_no`, `day_name` by `day_no`, `priority` by `priority_rank`.

## Step 3 - Measures
Paste everything from `powerbi/measures.dax`. View > Themes > Browse for themes > `powerbi/theme.json`.

## Step 4 - Page layout (16:9)
| Zone | Visual | Fields |
|---|---|---|
| Top-left | Slicers (4): Priority, Category, Quarter, Weekend | `dim_priority`, `dim_category`, `dim_date[quarter]`, `dim_date[is_weekend]` |
| Row 1 | 6 KPI cards | Total Tickets, Avg Resolution Hrs, SLA Breach %, Reopen %, Avg CSAT, Open Past SLA |
| Row 2 | Combo chart | X `month_name`; columns Total Tickets; line SLA Breach % |
| Row 3 left | Bar chart | `priority` x SLA Breach % |
| Row 3 middle | Bar chart | `category` x SLA Breach %, colour by measure `Breach Colour` |
| Row 3 right | Matrix heat-map | rows `day_name`, columns `created_hour`, values Total Tickets, background colour scale |
| Row 4 | Table | `agent_name`, Timed Tickets, Avg Resolution Hrs, SLA Breach % |

**Drill-down:** put `category` then `priority` in the category bar's axis and enable drill mode; add a drill-through page "Ticket detail" with `ticket_id`, `created_at`, `closed_at`, `resolution_hrs`, `status`.
**Page 2 "Data quality":** donut of `time_issue`, card Untimed Tickets (DQ).

## Step 5 - Check against the numbers
With no slicers selected you should see: **5,200** tickets, **30.07** avg hours, **31.54%** breach, **6.67%** reopen, **3.89** CSAT, **27** open past SLA. If these match, the model is wired correctly.
