-- =====================================================================
-- 04_views_and_plsql.sql : reporting views that Power BI connects to,
-- plus one small PL/SQL helper for the "who is about to breach" list.
-- =====================================================================

CREATE OR REPLACE VIEW vw_ticket_detail AS
SELECT f.ticket_id, d.full_date AS created_date, d.month_no, d.month_name, d.quarter_name,
       d.day_name, d.is_weekend, f.created_hour, f.priority, p.priority_rank,
       f.category, a.agent_name, f.requester_dept, f.channel, f.status,
       f.reopen_count, f.is_reopened, f.csat, f.sla_target_hrs,
       f.resolution_hrs, f.sla_breached, f.open_age_hrs, f.open_breached, f.time_issue
FROM   fact_tickets f
JOIN   dim_date d     ON d.date_key = f.created_date_key
JOIN   dim_priority p ON p.priority = f.priority
JOIN   dim_agent a    ON a.agent_id = f.agent_id;

CREATE OR REPLACE VIEW vw_sla_by_priority AS
SELECT priority, priority_rank, COUNT(*) AS tickets,
       ROUND(AVG(resolution_hrs),2) AS avg_res_hrs,
       ROUND(100*AVG(sla_breached),2) AS breach_pct
FROM   vw_ticket_detail WHERE resolution_hrs IS NOT NULL
GROUP  BY priority, priority_rank;

CREATE OR REPLACE VIEW vw_monthly_kpi AS
SELECT month_no, month_name, COUNT(*) AS tickets,
       ROUND(AVG(resolution_hrs),2) AS avg_res_hrs,
       ROUND(100*AVG(sla_breached),2) AS breach_pct
FROM   vw_ticket_detail GROUP BY month_no, month_name;

CREATE OR REPLACE VIEW vw_data_quality AS
SELECT NVL(time_issue,'ok') AS time_status, COUNT(*) AS tickets
FROM   fact_tickets GROUP BY NVL(time_issue,'ok');

-- PL/SQL: lists open tickets that have used >= p_pct % of their SLA window
CREATE OR REPLACE PROCEDURE sp_sla_at_risk (p_pct IN NUMBER DEFAULT 80) AS
BEGIN
  FOR r IN (SELECT ticket_id, priority, open_age_hrs, sla_target_hrs,
                   ROUND(100 * open_age_hrs / sla_target_hrs) AS used_pct
            FROM   fact_tickets
            WHERE  status IN ('Open','In Progress')
            AND    100 * open_age_hrs / sla_target_hrs >= p_pct
            ORDER  BY used_pct DESC FETCH FIRST 25 ROWS ONLY) LOOP
    DBMS_OUTPUT.PUT_LINE(r.ticket_id || ' | ' || r.priority || ' | '
                         || r.used_pct || '% of SLA used');
  END LOOP;
END sp_sla_at_risk;
/
-- usage:  SET SERVEROUTPUT ON;  EXEC sp_sla_at_risk(80);
