# 6. Test cases & acceptance criteria

## Test cases from the brief
| Test case | How it is handled | Where to see it |
|---|---|---|
| Reopened tickets | `reopen_count` and `is_reopened` kept; Reopen % KPI; per-category view | Insights 5, SQL Q7 |
| Tickets with no close time | Detected (44), excluded from time/SLA KPIs, kept in volume | DQ report R4a, SQL Q9 |
| Weekends | `created_weekend` flag; weekday vs weekend comparison | Insights 3, SQL Q5 |
| Also found in the data | Duplicates, mixed date formats, label variants, close-before-create | DQ report R1-R4b |

## Acceptance criteria
| Criterion | Status | Evidence |
|---|---|---|
| Avg resolution time correct | Met | Python = SQL = 30.07 h; `verification.md` |
| SLA breach % correct | Met | Python = SQL = 31.54 %, also per priority |
| Resolution time verified for 20 tickets | Met | 20-ticket table in `verification.md`, all agree to 0.01 h |
| Tickets by priority and category shown | Met | Dashboard + Power BI guide Row 3 |
| Timestamp audit | Met | SQL Q10 returns 0 mismatches |
