# 3. Data-quality report

The raw export held **5,265 rows**. After cleaning, **5,200 tickets** remain, and **5,079** of them can be timed. Here is what was wrong and what was done. Counts come straight from `docs/dq_log.csv`, written by the cleaning script.

| # | What we found | Rows | What we did | Why |
|---|---|---:|---|---|
| R1 | Duplicate ticket IDs | 65 | Kept the first, dropped the rest | A ticket can only be counted once |
| R2 | Dates written `dd-mm-yyyy hh:mm` instead of ISO | 150 | Parsed with two explicit formats | `01-02-2025` is ambiguous if you let a library guess, so formats are named, and the script stops if anything fails to parse |
| R3a | Priority written as `P1`, `HIGH`, `Med`... | 260 | Mapped to Critical / High / Medium / Low | Otherwise SLA targets can't be applied |
| R3b | Category typos (`Netwrk`, `S/W`, `e-mail`...) | 90 | Mapped to the standard list | Otherwise one category appears as several |
| R3c | Category missing | 55 | Labelled **Uncategorised** | Hiding them would understate volume |
| R3d | Agent name missing | 70 | Filled from the agent ID | The ID was always present |
| R4a | Closed ticket with **no close time** | 44 | Kept in volume, excluded from time/SLA KPIs | No honest way to time it |
| R4b | Close time **earlier** than create time | 29 | Same as above | Looks like an entry error; guessing would bias results |
| R5 | Tickets still open on 1 Jan 2026 | 48 | Treated as backlog, judged on age | They are real, just unfinished |

**Result:** 121 of 5,200 tickets (2.3%) are left out of resolution and SLA figures: **73** that cannot be timed (44 with no close time + 29 closed-before-created) and **48** still open. All 121 still count towards ticket volume.

The 73 untimed tickets are only 1.4% of the data, so they are unlikely to move any conclusion, but they are reported on the dashboard (Untimed Tickets) so the number stays visible and someone can chase the source system.

## How we know the cleaning is right
`docs/verification.md` shows two independent checks that both pass: pandas and SQL give identical KPIs, and 20 tickets re-timed straight from the raw file match the pipeline to within 0.01 h.
