"""
Step 2 - Clean the raw tickets, derive the KPI columns, and write a star schema.
Every fix is counted and written to docs/dq_log.csv so the data-quality report
is backed by numbers, not by opinion.
"""
import numpy as np, pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = pd.read_csv(ROOT / "data/raw/helpdesk_tickets_raw.csv", dtype=str)
log = []
def note(rule, issue, n, action): log.append(dict(rule=rule, issue=issue, rows_affected=int(n), action=action))
note("R0", "Raw rows loaded", len(raw), "-")

# R1 duplicates ------------------------------------------------------------------
n = raw.duplicated("ticket_id").sum()
df = raw.drop_duplicates("ticket_id", keep="first").copy()
note("R1", "Duplicate ticket_id rows", n, "Dropped, first occurrence kept")

# R2 dates: two formats were found in the export ----------------------------------
def parse(s):
    a = pd.to_datetime(s, format="%Y-%m-%d %H:%M:%S", errors="coerce")
    b = pd.to_datetime(s, format="%d-%m-%Y %H:%M", errors="coerce")
    return a.fillna(b)
for c in ["created_at", "closed_at"]:
    before = df[c].notna().sum()
    alt = df[c].notna() & ~df[c].fillna("").str.match(r"^\d{4}-")
    df[c + "_alt"] = alt
    df[c] = parse(df[c])
    assert df[c].notna().sum() == before, f"unparseable {c}"
note("R2", "Dates in dd-mm-yyyy hh:mm instead of ISO", (df.created_at_alt | df.closed_at_alt).sum(), "Parsed with explicit formats (no guessing)")
df = df.drop(columns=["created_at_alt", "closed_at_alt"])

# R3 labels -------------------------------------------------------------------------
pmap = {"critical": "Critical", "p1": "Critical", "high": "High", "p2": "High",
        "medium": "Medium", "med": "Medium", "p3": "Medium", "low": "Low", "p4": "Low"}
p = df.priority.str.strip().str.lower().map(pmap)
note("R3a", "Non-standard priority labels (P1, HIGH, Med...)", (df.priority != p).sum(), "Mapped to Critical/High/Medium/Low")
df["priority"] = p
cmap = {"network": "Network", "netwrk": "Network", "s/w": "Software", "hardwares": "Hardware",
        "e-mail": "Email", "password": "Password & Access"}
cat = df.category.str.strip()
fixed = cat.str.lower().map(cmap)
note("R3b", "Misspelt / variant category labels", (fixed.notna() & (fixed != cat)).sum(), "Mapped to standard category")
cat = fixed.fillna(cat)
note("R3c", "Missing category", cat.isna().sum(), "Set to 'Uncategorised' (kept in volume counts)")
df["category"] = cat.fillna("Uncategorised")
note("R3d", "Missing agent_name", df.agent_name.isna().sum(), "Back-filled from agent_id lookup")
lookup = df.dropna(subset=["agent_name"]).drop_duplicates("agent_id").set_index("agent_id").agent_name
df["agent_name"] = df.agent_name.fillna(df.agent_id.map(lookup))

for c in ["reopen_count"]: df[c] = df[c].astype(int)
df["csat"] = pd.to_numeric(df.csat)

# R4 close-time problems -------------------------------------------------------------
done = df.status.isin(["Closed", "Reopened"])
no_close = done & df.closed_at.isna()
neg = df.closed_at.notna() & (df.closed_at < df.created_at)
note("R4a", "Closed/Reopened ticket with no close time", no_close.sum(), "Kept for volume; excluded from resolution & SLA metrics")
note("R4b", "Close time earlier than created time", neg.sum(), "Kept for volume; excluded from resolution & SLA metrics (not guessed)")
df["time_issue"] = np.select([no_close, neg], ["no_close_time", "closed_before_created"], "")

# R5 derived KPI columns --------------------------------------------------------------
SLA = {"Critical": 4, "High": 8, "Medium": 24, "Low": 72}
df["sla_target_hrs"] = df.priority.map(SLA)
valid = done & df.closed_at.notna() & ~neg
df["resolution_hrs"] = ((df.closed_at - df.created_at).dt.total_seconds() / 3600).where(valid).round(2)
df["sla_breached"] = np.where(valid, (df.resolution_hrs > df.sla_target_hrs).astype(float), np.nan)
SNAP = pd.Timestamp("2026-01-01")
is_open = df.status.isin(["Open", "In Progress"])
df["open_age_hrs"] = ((SNAP - df.created_at).dt.total_seconds() / 3600).where(is_open).round(1)
df["open_breached"] = np.where(is_open, (df.open_age_hrs > df.sla_target_hrs).astype(float), np.nan)
df["created_weekend"] = (df.created_at.dt.dayofweek >= 5).astype(int)
df["created_hour"] = df.created_at.dt.hour
df["is_reopened"] = (df.reopen_count > 0).astype(int)
note("R5", "Tickets still open at snapshot (2026-01-01)", is_open.sum(), "Tracked as backlog; SLA judged on age")
note("R6", "Clean rows written", len(df), "-")
note("R7", "Rows usable for resolution-time KPIs", valid.sum(), "-")

# ---------- outputs: flat file + star schema ----------
C = ROOT / "data/clean"; C.mkdir(exist_ok=True)
df = df.sort_values("created_at").reset_index(drop=True)
df.to_csv(C / "tickets_clean.csv", index=False)

d = pd.DataFrame({"date": pd.date_range("2025-01-01", "2025-12-31")})
d["date_key"] = d.date.dt.strftime("%Y%m%d").astype(int)
d["year"], d["month_no"], d["month_name"] = d.date.dt.year, d.date.dt.month, d.date.dt.strftime("%b")
d["quarter"] = "Q" + d.date.dt.quarter.astype(str)
d["day_name"], d["day_no"] = d.date.dt.day_name(), d.date.dt.dayofweek + 1
d["is_weekend"] = (d.day_no >= 6).astype(int)
d.to_csv(C / "dim_date.csv", index=False)
pr = pd.DataFrame({"priority": list(SLA), "priority_rank": [1, 2, 3, 4], "sla_target_hrs": list(SLA.values())})
pr.to_csv(C / "dim_priority.csv", index=False)
pd.DataFrame({"category": sorted(df.category.unique())}).rename_axis("category_key").reset_index().to_csv(C / "dim_category.csv", index=False)
df[["agent_id", "agent_name"]].drop_duplicates().sort_values("agent_id").to_csv(C / "dim_agent.csv", index=False)

fact = df.assign(created_date_key=df.created_at.dt.strftime("%Y%m%d").astype(int))[
    ["ticket_id", "created_date_key", "created_at", "closed_at", "priority", "category", "agent_id",
     "requester_dept", "channel", "status", "reopen_count", "is_reopened", "csat", "sla_target_hrs",
     "resolution_hrs", "sla_breached", "open_age_hrs", "open_breached", "created_weekend", "created_hour", "time_issue"]]
fact.to_csv(C / "fact_tickets.csv", index=False)

pd.DataFrame(log).to_csv(ROOT / "docs/dq_log.csv", index=False)
print(pd.DataFrame(log).to_string(index=False))
