OPTIONS (SKIP=1)
-- SQL*Loader control file. Example (repeat per table):
--   sqlldr helpdesk/****@XEPDB1 control=02_load.ctl log=load_fact.log
-- Dimensions load the same way: change INFILE / INTO TABLE / column list.
LOAD DATA
INFILE '../data/clean/fact_tickets.csv'
APPEND
INTO TABLE fact_tickets
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
(
  ticket_id, created_date_key,
  created_at  TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
  closed_at   TIMESTAMP "YYYY-MM-DD HH24:MI:SS",
  priority, category, agent_id, requester_dept, channel, status,
  reopen_count, is_reopened, csat, sla_target_hrs, resolution_hrs, sla_breached,
  open_age_hrs, open_breached, created_weekend, created_hour, time_issue
)
-- NOTE: the CSV has a header row -> add  OPTIONS (SKIP=1)  as the first line of this file
--       or load through SQL Developer's "Import Data" wizard, which handles headers for you.
