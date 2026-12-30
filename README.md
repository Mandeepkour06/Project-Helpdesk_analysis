# Project 27 - IT Help-Desk Ticket Analysis

> How long do tickets take, how often do we miss the SLA, and **where** is it going wrong?

A year of help-desk tickets, cleaned in **Python**, modelled and queried in **Oracle SQL**, and presented as an SLA dashboard for **Power BI**.

**Headline:** 31.5% of tickets miss SLA. Hardware (55%), weekend tickets (49%) and one overloaded agent (51%) explain most of it. See `docs/04_insights_summary.md`.

![schema](images/star_schema.png)

## Folder map
| Folder | What's inside |
|---|---|
| `python/` | 01 generate data, 02 clean, 03 verify + analyse, 04 charts, 05 dashboard builder |
| `sql/` | `01_ddl.sql`, `02_load.ctl`, `03_queries.sql` (11 queries), `04_views_and_plsql.sql` |
| `data/` | `raw/` dirty export, `clean/` fact + dimension CSVs |
| `docs/` | Problem & KPIs, data model, DQ report, insights, Power BI guide, test cases, demo script, verification |
| `dashboard/` | `helpdesk_dashboard.html`: 5 tabs (Overview, Deep dive, Agents, Backlog, Data quality), 7 slicers, live takeaways, light/dark theme, CSV export. Works offline |
| `powerbi/` | DAX measures and theme |

## Run it
```bash
./run_all.sh        # or run the six python/ scripts in order
```
Needs Python 3.10+. Outputs: cleaned CSVs in `data/clean/`, `docs/verification.md`, `dashboard/helpdesk_dashboard.html`, `report/Project27_Report.pdf`.

Then run the `sql/` scripts in order in SQL Developer, and follow `docs/05_powerbi_build_guide.md`.

## Things to know (honest notes)
- **Data is synthetic.** It was generated with a fixed seed and realistic patterns, with the brief's problem cases deliberately injected. To use a real dataset (e.g. a Kaggle help-desk export), map its columns to `data/raw` and re-run step 2.
- **Oracle was not available when this was built.** The SQL is written for Oracle 19c/21c; its logic was verified by running equivalent queries on SQLite (matching results). Run it on your Oracle instance before submitting, and fix any small syntax differences.
- **The `.pbix` must be saved from Power BI Desktop**; the guide and DAX make that a short job.
- The 5-minute demo video and GitHub repository are yours to record/publish; script included.
