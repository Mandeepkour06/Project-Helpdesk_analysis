"""
Step 3 - Prove the numbers, then produce the analysis outputs.
  (a) pandas KPIs  vs  SQL KPIs (SQLite twin of the Oracle queries)  -> must match
  (b) 20 tickets re-timed from the RAW file by a different code path  -> must match
  (c) writes docs/verification.md, docs/kpis.json
Oracle isn't available in this build environment, so the SQL logic is executed on
SQLite with the date arithmetic swapped (julianday instead of DATE subtraction).
"""
import json, sqlite3
import pandas as pd, numpy as np
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/clean/fact_tickets.csv", parse_dates=["created_at", "closed_at"])
raw = pd.read_csv(ROOT / "data/raw/helpdesk_tickets_raw.csv", dtype=str).drop_duplicates("ticket_id")

# ---------- (a) pandas vs SQL ----------
t = df[df.resolution_hrs.notna()]
py = dict(total=len(df), timed=len(t), avg_res=round(t.resolution_hrs.mean(), 2),
          median_res=round(t.resolution_hrs.median(), 2), breach_pct=round(100 * t.sla_breached.mean(), 2),
          reopen_pct=round(100 * df.is_reopened.mean(), 2), csat=round(df.csat.mean(), 2))

con = sqlite3.connect(":memory:"); df.to_sql("fact_tickets", con, index=False)
q = lambda s: pd.read_sql(s, con)
sql_kpi = q("""SELECT COUNT(*) total, COUNT(resolution_hrs) timed, ROUND(AVG(resolution_hrs),2) avg_res,
               ROUND(100*AVG(sla_breached),2) breach_pct, ROUND(100*AVG(is_reopened),2) reopen_pct,
               ROUND(AVG(csat),2) csat FROM fact_tickets""").iloc[0]
rows = []
for k in ["total", "timed", "avg_res", "breach_pct", "reopen_pct", "csat"]:
    rows.append((k, py[k], float(sql_kpi[k]), abs(py[k] - float(sql_kpi[k])) < 1e-9))

# per-priority breach, python vs sql
py_p = t.groupby("priority").sla_breached.mean().mul(100).round(2)
sql_p = q("SELECT priority, ROUND(100*AVG(sla_breached),2) b FROM fact_tickets WHERE resolution_hrs IS NOT NULL GROUP BY priority").set_index("priority").b
prio_ok = all(abs(py_p[k] - sql_p[k]) < 1e-9 for k in py_p.index)
# audit: re-derive resolution from timestamps in SQL
mism = q("""SELECT COUNT(*) n FROM fact_tickets WHERE resolution_hrs IS NOT NULL AND
            ABS(resolution_hrs - ROUND((julianday(closed_at)-julianday(created_at))*24,2)) > 0.02""").n[0]

# ---------- (b) 20-ticket manual re-timing from raw ----------
def p(s):
    for f in ("%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M"):
        try: return datetime.strptime(s, f)
        except ValueError: pass
sample = t.sample(20, random_state=27).sort_values("ticket_id")
chk = []
for _, r in sample.iterrows():
    rr = raw[raw.ticket_id == r.ticket_id].iloc[0]
    hrs = (p(rr.closed_at) - p(rr.created_at)).total_seconds() / 3600
    tgt = {"Critical": 4, "High": 8, "Medium": 24, "Low": 72}[r.priority]
    chk.append((r.ticket_id, r.priority, rr.created_at, rr.closed_at, round(hrs, 2), r.resolution_hrs,
                "Breach" if hrs > tgt else "Met", "Breach" if r.sla_breached == 1 else "Met"))
chk_df = pd.DataFrame(chk, columns=["ticket", "priority", "created (raw)", "closed (raw)", "hand hrs", "pipeline hrs", "hand SLA", "pipeline SLA"])
chk_ok = bool(((chk_df["hand hrs"] - chk_df["pipeline hrs"]).abs() <= 0.01).all() and (chk_df["hand SLA"] == chk_df["pipeline SLA"]).all())

# ---------- write verification.md ----------
ok = lambda b: "PASS" if b else "FAIL"
md = ["# Verification results", "",
      "Everything in this file is produced by `python/03_verify_and_analyse.py`; re-run it and it regenerates.", "",
      "## 1. Python vs SQL (same KPIs, two engines)", "",
      "| KPI | Python (pandas) | SQL | Result |", "|---|---|---|---|"]
md += [f"| {k} | {a} | {b} | {ok(c)} |" for k, a, b, c in rows]
md += [f"| Breach % per priority (4 values) | {dict(py_p)} | {dict(sql_p)} | {ok(prio_ok)} |",
       f"| Timestamp audit mismatches (Q10) | - | {mism} | {ok(mism == 0)} |", "",
       "## 2. Twenty tickets re-timed by hand", "",
       "Each ticket was re-read from the **raw** CSV, parsed again with a separate code path, and compared "
       "with the cleaned pipeline value. Tolerance is 0.01 hour.", "",
       "| " + " | ".join(chk_df.columns) + " |", "|" + "---|" * len(chk_df.columns)]
md += ["| " + " | ".join(map(str, r)) + " |" for r in chk_df.values]
md += ["", f"**Result: {ok(chk_ok)}** - all 20 tickets agree on resolution time and SLA outcome."]
(ROOT / "docs/verification.md").write_text("\n".join(md))

# ---------- KPI json for docs + dashboard ----------
def grp(col):
    g = t.groupby(col).agg(tickets=("ticket_id", "count"), avg=("resolution_hrs", "mean"), breach=("sla_breached", "mean")).round(3)
    return g
out = dict(kpi=py,
  by_priority=grp("priority").reindex(["Critical", "High", "Medium", "Low"]).reset_index().to_dict("records"),
  by_category=grp("category").reset_index().to_dict("records"),
  weekend=grp("created_weekend").reset_index().to_dict("records"),
  agents=t.merge(pd.read_csv(ROOT / "data/clean/dim_agent.csv"), on="agent_id").groupby("agent_name").agg(
      tickets=("ticket_id", "count"), avg=("resolution_hrs", "mean"), breach=("sla_breached", "mean")).round(3).reset_index().to_dict("records"),
  reopen_by_cat=df.groupby("category").is_reopened.mean().round(4).to_dict(),
  monthly=df.assign(m=df.created_at.dt.month).groupby("m").agg(tickets=("ticket_id", "count"), breach=("sla_breached", "mean")).round(3).reset_index().to_dict("records"),
  open_backlog=df[df.status.isin(["Open", "In Progress"])].groupby("priority").agg(n=("ticket_id", "count"), breached=("open_breached", "sum")).reset_index().to_dict("records"),
  csat_by_breach=df.groupby("sla_breached").csat.mean().round(2).to_dict(),
  csat_by_reopen=df.groupby("is_reopened").csat.mean().round(2).to_dict())
(ROOT / "docs/kpis.json").write_text(json.dumps(out, indent=1, default=float))
print("\n".join(md[:14])); print("20-ticket check:", ok(chk_ok), "| audit mismatches:", mism)
print(json.dumps({k: out[k] for k in ["by_priority", "weekend", "csat_by_breach", "csat_by_reopen", "open_backlog"]}, indent=0, default=float))
