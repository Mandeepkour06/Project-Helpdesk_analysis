# Verification results

Everything in this file is produced by `python/03_verify_and_analyse.py`; re-run it and it regenerates.

## 1. Python vs SQL (same KPIs, two engines)

| KPI | Python (pandas) | SQL | Result |
|---|---|---|---|
| total | 5200 | 5200.0 | PASS |
| timed | 5079 | 5079.0 | PASS |
| avg_res | 30.07 | 30.07 | PASS |
| breach_pct | 31.54 | 31.54 | PASS |
| reopen_pct | 6.67 | 6.67 | PASS |
| csat | 3.89 | 3.89 | PASS |
| Breach % per priority (4 values) | {'Critical': np.float64(37.31), 'High': np.float64(35.09), 'Low': np.float64(29.31), 'Medium': np.float64(30.59)} | {'Critical': np.float64(37.31), 'High': np.float64(35.09), 'Low': np.float64(29.31), 'Medium': np.float64(30.59)} | PASS |
| Timestamp audit mismatches (Q10) | - | 0 | PASS |

## 2. Twenty tickets re-timed by hand

Each ticket was re-read from the **raw** CSV, parsed again with a separate code path, and compared with the cleaned pipeline value. Tolerance is 0.01 hour.

| ticket | priority | created (raw) | closed (raw) | hand hrs | pipeline hrs | hand SLA | pipeline SLA |
|---|---|---|---|---|---|---|---|
| INC100227 | Critical | 2025-12-17 06:27:52 | 2025-12-17 08:33:41 | 2.1 | 2.1 | Met | Met |
| INC100437 | Medium | 2025-08-06 13:04:09 | 2025-08-06 23:05:44 | 10.03 | 10.03 | Met | Met |
| INC100514 | Low | 2025-12-09 11:17:36 | 2025-12-12 14:30:07 | 75.21 | 75.21 | Breach | Breach |
| INC100561 | Medium | 2025-04-28 12:01:38 | 2025-04-28 23:25:02 | 11.39 | 11.39 | Met | Met |
| INC100577 | Medium | 2025-11-13 14:50:56 | 2025-11-14 01:13:50 | 10.38 | 10.38 | Met | Met |
| INC100833 | High | 2025-02-14 15:12:25 | 2025-02-14 19:53:10 | 4.68 | 4.68 | Met | Met |
| INC100848 | Critical | 2025-05-26 13:16:20 | 2025-05-26 14:29:36 | 1.22 | 1.22 | Met | Met |
| INC101369 | Medium | 2025-04-21 15:50:31 | 2025-04-21 21:26:37 | 5.6 | 5.6 | Met | Met |
| INC101551 | Medium | 2025-07-30 09:13:56 | 2025-07-31 04:51:42 | 19.63 | 19.63 | Met | Met |
| INC102020 | High | 2025-01-27 10:20:34 | 2025-01-28 01:35:01 | 15.24 | 15.24 | Breach | Breach |
| INC102161 | Medium | 2025-10-23 16:56:39 | 2025-10-25 06:12:12 | 37.26 | 37.26 | Breach | Breach |
| INC102607 | Medium | 2025-03-19 16:03:48 | 2025-03-20 01:14:16 | 9.17 | 9.17 | Met | Met |
| INC102820 | Medium | 2025-11-14 14:03:48 | 2025-11-14 19:11:45 | 5.13 | 5.13 | Met | Met |
| INC103185 | Medium | 2025-11-19 21:05:20 | 2025-11-20 02:01:30 | 4.94 | 4.94 | Met | Met |
| INC103334 | Medium | 2025-06-04 11:30:09 | 2025-06-07 23:39:48 | 84.16 | 84.16 | Breach | Breach |
| INC103937 | High | 2025-12-01 07:10:59 | 2025-12-01 10:00:15 | 2.82 | 2.82 | Met | Met |
| INC103970 | Medium | 2025-11-19 16:31:55 | 2025-11-21 00:52:36 | 32.34 | 32.34 | Breach | Breach |
| INC104181 | Medium | 2025-04-30 13:53:25 | 2025-05-02 15:34:42 | 49.69 | 49.69 | Breach | Breach |
| INC104320 | Low | 2025-03-24 22:10:05 | 2025-04-03 05:11:23 | 223.02 | 223.02 | Breach | Breach |
| INC104834 | Medium | 2025-09-29 06:00:48 | 2025-09-30 00:11:17 | 18.17 | 18.17 | Met | Met |

**Result: PASS** - all 20 tickets agree on resolution time and SLA outcome.