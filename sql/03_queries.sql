-- =====================================================================
-- 03_queries.sql : the analysis questions, one query each.
-- Rule used everywhere: resolution/SLA metrics only look at rows where
-- resolution_hrs IS NOT NULL (closed tickets with a valid close time).
-- =====================================================================

-- Q1  Headline KPIs ---------------------------------------------------
SELECT COUNT(*)                                             AS total_tickets,
       COUNT(resolution_hrs)                                AS timed_tickets,
       ROUND(AVG(resolution_hrs), 2)                        AS avg_resolution_hrs,
       ROUND(MEDIAN(resolution_hrs), 2)                     AS median_resolution_hrs,
       ROUND(100 * AVG(sla_breached), 2)                    AS sla_breach_pct,
       ROUND(100 * AVG(is_reopened), 2)                     AS reopen_pct,
       ROUND(AVG(csat), 2)                                  AS avg_csat
FROM   fact_tickets;

-- Q2  SLA breach % and avg resolution by priority ---------------------
SELECT f.priority,
       COUNT(*)                          AS tickets,
       ROUND(AVG(f.resolution_hrs), 2)   AS avg_res_hrs,
       SUM(f.sla_breached)               AS breached,
       ROUND(100 * AVG(f.sla_breached), 2) AS breach_pct
FROM   fact_tickets f JOIN dim_priority p ON p.priority = f.priority
WHERE  f.resolution_hrs IS NOT NULL
GROUP  BY f.priority, p.priority_rank
ORDER  BY p.priority_rank;

-- Q3  Volume and breach by category -----------------------------------
SELECT category,
       COUNT(*)                                     AS tickets,
       ROUND(100 * RATIO_TO_REPORT(COUNT(*)) OVER (), 1) AS share_pct,
       ROUND(100 * AVG(sla_breached), 2)            AS breach_pct,
       ROUND(AVG(resolution_hrs), 2)                AS avg_res_hrs
FROM   fact_tickets
GROUP  BY category
ORDER  BY tickets DESC;

-- Q4  Monthly trend with month-over-month change (LAG) ----------------
WITH m AS (
  SELECT d.month_no, d.month_name, COUNT(*) AS tickets,
         ROUND(100 * AVG(f.sla_breached), 2) AS breach_pct
  FROM   fact_tickets f JOIN dim_date d ON d.date_key = f.created_date_key
  GROUP  BY d.month_no, d.month_name)
SELECT month_name, tickets,
       tickets - LAG(tickets) OVER (ORDER BY month_no)                         AS mom_change,
       SUM(tickets) OVER (ORDER BY month_no)                                   AS running_total,
       breach_pct
FROM   m ORDER BY month_no;

-- Q5  Weekend vs weekday tickets (test case: weekends) ----------------
SELECT CASE created_weekend WHEN 1 THEN 'Weekend' ELSE 'Weekday' END AS created_on,
       COUNT(*)                          AS tickets,
       ROUND(AVG(resolution_hrs), 2)     AS avg_res_hrs,
       ROUND(100 * AVG(sla_breached), 2) AS breach_pct
FROM   fact_tickets
GROUP  BY created_weekend;

-- Q6  Agent scorecard with ranking (RANK / DENSE_RANK) ----------------
SELECT a.agent_name, COUNT(*) AS tickets_closed,
       ROUND(AVG(f.resolution_hrs), 2)            AS avg_res_hrs,
       ROUND(100 * AVG(f.sla_breached), 2)        AS breach_pct,
       RANK()       OVER (ORDER BY AVG(f.sla_breached))  AS breach_rank,
       DENSE_RANK() OVER (ORDER BY AVG(f.resolution_hrs)) AS speed_rank
FROM   fact_tickets f JOIN dim_agent a ON a.agent_id = f.agent_id
WHERE  f.resolution_hrs IS NOT NULL
GROUP  BY a.agent_name
ORDER  BY breach_rank;

-- Q7  Reopened tickets (test case) ------------------------------------
SELECT category, COUNT(*) AS tickets, SUM(is_reopened) AS reopened,
       ROUND(100 * AVG(is_reopened), 2) AS reopen_pct
FROM   fact_tickets
GROUP  BY category ORDER BY reopen_pct DESC;

-- Q8  Open backlog already past SLA -----------------------------------
SELECT priority, COUNT(*) AS open_tickets, SUM(open_breached) AS already_breached,
       ROUND(AVG(open_age_hrs), 1) AS avg_age_hrs
FROM   fact_tickets
WHERE  status IN ('Open','In Progress')
GROUP  BY priority ORDER BY already_breached DESC;

-- Q9  Data-quality: tickets that cannot be timed (test case) ----------
SELECT time_issue, COUNT(*) AS tickets
FROM   fact_tickets
WHERE  time_issue IS NOT NULL
GROUP  BY time_issue;

-- Q10 Re-derive resolution hours straight from timestamps (audit) -----
--     Must equal the stored column -> proves the Python step is right.
SELECT COUNT(*) AS mismatches
FROM   fact_tickets
WHERE  resolution_hrs IS NOT NULL
AND    ABS(resolution_hrs -
       ROUND((CAST(closed_at AS DATE) - CAST(created_at AS DATE)) * 24, 2)) > 0.02;

-- Q11 Busiest hour x weekday (heat-map source) ------------------------
SELECT d.day_no, d.day_name, f.created_hour, COUNT(*) AS tickets
FROM   fact_tickets f JOIN dim_date d ON d.date_key = f.created_date_key
GROUP  BY d.day_no, d.day_name, f.created_hour
ORDER  BY d.day_no, f.created_hour;
