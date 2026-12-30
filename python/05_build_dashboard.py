"""Step 5 - build dashboard/helpdesk_dashboard.html (self-contained, no internet needed)."""
import json, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parents[1]
f = pd.read_csv(R/"data/clean/fact_tickets.csv", parse_dates=["created_at"])
ag = pd.read_csv(R/"data/clean/dim_agent.csv").set_index("agent_id").agent_name
P = ["Critical", "High", "Medium", "Low"]; C = sorted(f.category.unique()); A = sorted(ag.unique()); H = sorted(f.channel.unique()); DP = sorted(f.requester_dept.unique())
nn = lambda v: None if pd.isna(v) else float(v)
rows = [[int(r.created_at.month), int(r.created_at.dayofweek), int(r.created_at.hour), P.index(r.priority),
         C.index(r.category), A.index(ag[r.agent_id]), nn(r.resolution_hrs), nn(r.sla_breached),
         int(r.is_reopened), nn(r.csat), int(r.status in ("Open", "In Progress")), nn(r.open_breached), H.index(r.channel), DP.index(r.requester_dept)] for r in f.itertuples()]
data = json.dumps(dict(P=P, C=C, A=A, H=H, DP=DP, rows=rows, dq=pd.read_csv(R/"docs/dq_log.csv")[["rule","issue","rows_affected"]].values.tolist()), separators=(",", ":"))
html = (R/"dashboard/template.html").read_text().replace("__DATA__", data)
(R/"dashboard/helpdesk_dashboard.html").write_text(html)
print("dashboard bytes:", len(html))
