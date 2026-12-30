# 1. Problem statement & KPI definitions

## The situation
A mid-sized company runs a single IT help-desk with twelve agents. Staff raise tickets through a portal, email, phone or chat, and every ticket gets a priority that comes with a promise: *we'll fix it within X hours.* Those promises are the SLAs.

Management has a feeling that "things are slow", but nobody can say **where**, **when** or **for whom**. This project turns a year of ticket records (5,200 tickets, Jan-Dec 2025) into answers.

## What we want to find out
1. How long does a ticket actually take to resolve, and how often do we miss the SLA?
2. Is the problem spread evenly, or concentrated in certain priorities, categories, agents or times?
3. How big is the open backlog right now, and how much of it is already late?
4. Can we trust the data enough to act on it?

## SLA targets used
| Priority | Target (calendar hours) |
|---|---|
| Critical | 4 |
| High | 8 |
| Medium | 24 |
| Low | 72 |

*Design choice:* the clock runs on **calendar hours**, not business hours, because the help-desk export has no shift calendar. This is stated openly so nobody is surprised; weekends are analysed separately (see insights) rather than hidden.

## KPI dictionary
| KPI | Definition | Counted over |
|---|---|---|
| **Total tickets** | Distinct `ticket_id` after de-duplication | All clean rows |
| **Resolution time (h)** | `closed_at - created_at` in hours | Closed/Reopened tickets with a valid close time |
| **Avg / Median resolution** | Mean and median of the above (median shown because a few very slow tickets pull the mean up) | Timed tickets |
| **SLA breach %** | Timed tickets whose resolution time > target / all timed tickets | Timed tickets |
| **Reopen %** | Tickets with `reopen_count > 0` / all tickets | All clean rows |
| **Avg CSAT** | Mean of 1-5 satisfaction score (only ~55% of tickets have one) | Tickets with a score |
| **Open backlog** | Tickets with status Open / In Progress at the snapshot date, 1 Jan 2026 | Open tickets |
| **Open past SLA** | Open tickets whose age already exceeds their target | Open tickets |
| **Untimed tickets** | Closed tickets we cannot time (no close time, or closed before created) | DQ monitoring |

## Rules for awkward cases
- **Reopened tickets** use the *latest* close time held in the export; the reopen is counted separately in Reopen %.
- **No close time on a closed ticket**: kept in volume, left out of time/SLA KPIs. We do not invent a time.
- **Close before create**: treated as a data-entry error, excluded from time/SLA KPIs, **not** "fixed" by swapping values.
- **Weekend tickets**: kept, flagged with `created_weekend`, compared against weekdays.
