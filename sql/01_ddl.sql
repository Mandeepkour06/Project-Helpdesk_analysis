-- =====================================================================
-- Project 27 : IT Help-Desk Ticket Analysis      (Oracle 19c / XE 21c)
-- 01_ddl.sql : star schema  (1 fact + 4 dimensions)
-- Run as the project schema owner, e.g.  sqlplus helpdesk/****@XEPDB1 @01_ddl.sql
-- =====================================================================

-- clean re-run: ignore "table does not exist" errors
BEGIN
  FOR t IN (SELECT table_name FROM user_tables
            WHERE table_name IN ('FACT_TICKETS','DIM_DATE','DIM_PRIORITY','DIM_AGENT','DIM_CATEGORY')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
  END LOOP;
END;
/

CREATE TABLE dim_date (
  date_key     NUMBER(8)     PRIMARY KEY,           -- yyyymmdd
  full_date    DATE          NOT NULL,
  year_no      NUMBER(4)     NOT NULL,
  month_no     NUMBER(2)     NOT NULL,
  month_name   VARCHAR2(3)   NOT NULL,
  quarter_name VARCHAR2(2)   NOT NULL,
  day_name     VARCHAR2(9)   NOT NULL,
  day_no       NUMBER(1)     NOT NULL,              -- 1 = Monday
  is_weekend   NUMBER(1)     CHECK (is_weekend IN (0,1))
);

CREATE TABLE dim_priority (
  priority        VARCHAR2(10) PRIMARY KEY,
  priority_rank   NUMBER(1)    NOT NULL,
  sla_target_hrs  NUMBER(4)    NOT NULL             -- Critical 4, High 8, Medium 24, Low 72
);

CREATE TABLE dim_category (
  category_key NUMBER(2)     PRIMARY KEY,
  category     VARCHAR2(30)  NOT NULL UNIQUE
);

CREATE TABLE dim_agent (
  agent_id    VARCHAR2(6)  PRIMARY KEY,
  agent_name  VARCHAR2(30) NOT NULL
);

CREATE TABLE fact_tickets (
  ticket_id        VARCHAR2(12)  PRIMARY KEY,
  created_date_key NUMBER(8)     NOT NULL REFERENCES dim_date(date_key),
  created_at       TIMESTAMP     NOT NULL,
  closed_at        TIMESTAMP,
  priority         VARCHAR2(10)  NOT NULL REFERENCES dim_priority(priority),
  category         VARCHAR2(30)  NOT NULL REFERENCES dim_category(category),
  agent_id         VARCHAR2(6)   NOT NULL REFERENCES dim_agent(agent_id),
  requester_dept   VARCHAR2(20),
  channel          VARCHAR2(10),
  status           VARCHAR2(12)  NOT NULL CHECK (status IN ('Open','In Progress','Closed','Reopened')),
  reopen_count     NUMBER(2)     DEFAULT 0,
  is_reopened      NUMBER(1)     DEFAULT 0,
  csat             NUMBER(1)     CHECK (csat BETWEEN 1 AND 5),
  sla_target_hrs   NUMBER(4)     NOT NULL,
  resolution_hrs   NUMBER(8,2),                     -- NULL when the ticket cannot be timed
  sla_breached     NUMBER(1),                       -- NULL when resolution_hrs is NULL
  open_age_hrs     NUMBER(8,1),                     -- only for Open / In Progress
  open_breached    NUMBER(1),
  created_weekend  NUMBER(1),
  created_hour     NUMBER(2),
  time_issue       VARCHAR2(25)                     -- no_close_time | closed_before_created
);

CREATE INDEX ix_fact_date ON fact_tickets(created_date_key);
CREATE INDEX ix_fact_prio ON fact_tickets(priority, category);
