"""
Step 1 - Generate a realistic (synthetic) IT help-desk ticket dataset.

Why synthetic? The brief asks for a "help-desk ticket dataset". Public ones are
small or have different columns, so this script builds a year of tickets with
believable patterns AND deliberately injects the dirty-data problems listed in
the project's test cases (reopened tickets, no close time, weekends, duplicates,
bad labels, mixed date formats). Fixed seed => same file every run.
"""
import numpy as np, pandas as pd
from pathlib import Path

rng = np.random.default_rng(27)
N = 5200
OUT = Path(__file__).resolve().parents[1] / "data/raw/helpdesk_tickets_raw.csv"

categories = ["Password & Access", "Software", "Hardware", "Network", "Email", "Security"]
cat_w      = [0.24, 0.26, 0.16, 0.14, 0.12, 0.08]
cat_speed  = {"Password & Access": 0.5, "Software": 1.0, "Hardware": 1.6,
              "Network": 1.3, "Email": 0.8, "Security": 1.1}
prio_by_cat = {  # Critical, High, Medium, Low
    "Password & Access": [0.02, 0.10, 0.48, 0.40], "Software": [0.04, 0.16, 0.50, 0.30],
    "Hardware": [0.05, 0.20, 0.45, 0.30],          "Network": [0.15, 0.30, 0.40, 0.15],
    "Email": [0.05, 0.15, 0.50, 0.30],             "Security": [0.30, 0.35, 0.28, 0.07]}
prios = ["Critical", "High", "Medium", "Low"]
median_hrs = {"Critical": 2.5, "High": 5, "Medium": 15, "Low": 44}
depts = ["Finance", "HR", "Sales", "Engineering", "Operations", "Marketing"]
channels = ["Portal", "Email", "Phone", "Chat"]
agents = {f"AG{i:02d}": f for i, f in zip(range(1, 13),
          [0.8, 0.9, 1.0, 1.0, 1.0, 1.05, 1.1, 1.1, 1.15, 1.2, 1.3, 1.7])}
agent_names = ["Aarav", "Diya", "Kabir", "Meera", "Rohan", "Ananya",
               "Vikram", "Ishita", "Arjun", "Naina", "Sahil", "Tara"]

# created_at: more tickets Mon-Fri, peaking 10:00-12:00 and 14:00-16:00
days = pd.date_range("2025-01-01", "2025-12-31")
dw = np.where(days.dayofweek < 5, 1.0, 0.18) * (1 + 0.25 * np.isin(days.month, [4, 9, 10]))
day_pick = rng.choice(days, N, p=dw / dw.sum())
hr_w = np.array([1,1,1,1,1,1,2,4,8,12,14,13,9,10,13,14,11,7,4,3,2,2,1,1], float)
hours = rng.choice(24, N, p=hr_w / hr_w.sum())
created = pd.to_datetime(day_pick) + pd.to_timedelta(hours, "h") \
        + pd.to_timedelta(rng.integers(0, 3600, N), "s")

cat = rng.choice(categories, N, p=cat_w)
prio = np.array([rng.choice(prios, p=prio_by_cat[c]) for c in cat])
agent = rng.choice(list(agents), N)
weekend = pd.Series(created).dt.dayofweek.values >= 5
res_h = np.array([median_hrs[p] for p in prio]) * np.array([cat_speed[c] for c in cat]) \
        * np.array([agents[a] for a in agent]) * np.where(weekend, 1.7, 1.0) \
        * rng.lognormal(0, 0.75, N)
closed = created + pd.to_timedelta(res_h, "h")

reopen = rng.random(N) < 0.065
status = np.where(reopen, "Reopened", "Closed")
reopen_count = np.where(reopen, rng.choice([1, 2, 3], N, p=[.8, .15, .05]), 0)

snapshot = pd.Timestamp("2026-01-01")
still_open = (closed >= snapshot) | ((created > "2025-12-27") & (rng.random(N) < 0.6))
status = np.where(still_open, rng.choice(["Open", "In Progress"], N), status)
closed = pd.Series(closed).where(~still_open)

df = pd.DataFrame({
    "ticket_id": [f"INC{100000 + i}" for i in range(N)],
    "created_at": created, "closed_at": closed,
    "priority": prio, "category": cat, "status": status, "reopen_count": reopen_count,
    "agent_id": agent, "agent_name": [agent_names[int(a[2:]) - 1] for a in agent],
    "requester_dept": rng.choice(depts, N, p=[.18, .08, .22, .30, .14, .08]),
    "channel": rng.choice(channels, N, p=[.42, .25, .18, .15]),
    "csat": np.where(rng.random(N) < 0.55, rng.choice([1, 2, 3, 4, 5], N, p=[.05, .08, .17, .35, .35]), np.nan)})

# ---------------- inject dirt (this is what the cleaning step must catch) ----------------
fmt = "%Y-%m-%d %H:%M:%S"
df["created_at"] = df["created_at"].dt.strftime(fmt)
df["closed_at"] = pd.to_datetime(df["closed_at"]).dt.strftime(fmt)
idx = lambda n: rng.choice(df.index, n, replace=False)

for i in idx(150):   # mixed date format
    df.loc[i, "created_at"] = pd.to_datetime(df.loc[i, "created_at"]).strftime("%d-%m-%Y %H:%M")
    if isinstance(df.loc[i, "closed_at"], str):
        df.loc[i, "closed_at"] = pd.to_datetime(df.loc[i, "closed_at"]).strftime("%d-%m-%Y %H:%M")
variants = {"Critical": ["critical", "P1", "CRITICAL"], "High": ["high", "P2", "HIGH"],
            "Medium": ["medium", "P3", "Med"], "Low": ["low", "P4", "LOW"]}
for i in idx(260):
    df.loc[i, "priority"] = rng.choice(variants[df.loc[i, "priority"]])
for i in idx(90):
    df.loc[i, "category"] = rng.choice(["network", "Netwrk", "S/W", "Hardwares", "e-mail", "Password"])
df.loc[idx(55), "category"] = np.nan
for i in idx(45):    # closed but no close time
    if df.loc[i, "status"] in ("Closed", "Reopened"): df.loc[i, "closed_at"] = np.nan
for i in idx(30):    # closed before created (data-entry error)
    if isinstance(df.loc[i, "closed_at"], str) and df.loc[i, "status"] != "Open":
        c = pd.to_datetime(df.loc[i, "created_at"], dayfirst=("-" in df.loc[i, "created_at"][:4] or df.loc[i, "created_at"][2] == "-"))
        df.loc[i, "closed_at"] = (c - pd.Timedelta(hours=float(rng.integers(1, 30)))).strftime(fmt)
df.loc[idx(70), "agent_name"] = np.nan
dups = df.sample(65, random_state=3)
df = pd.concat([df, dups]).sample(frac=1, random_state=4).reset_index(drop=True)

df.to_csv(OUT, index=False)
print(f"Wrote {len(df):,} raw rows -> {OUT}")
