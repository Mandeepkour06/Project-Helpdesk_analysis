"""Step 4 - static charts for the docs + star-schema diagram."""
import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path
R = Path(__file__).resolve().parents[1]; k = json.load(open(R/"docs/kpis.json"))
INK, MUTE, BLUE, RED, GRID = "#1f2a44", "#7a869a", "#2f6fed", "#e5484d", "#e8ecf3"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID, "axes.labelcolor": MUTE,
                     "xtick.color": MUTE, "ytick.color": MUTE, "axes.spines.top": False, "axes.spines.right": False})

def hbar(items, title, fn, sub=None, hi=None):
    items = sorted(items, key=lambda x: x[1]); fig, ax = plt.subplots(figsize=(7.2, 0.34*len(items)+1.5))
    cols = [RED if (hi and n in hi) else BLUE for n, _ in items]
    b = ax.barh([n for n, _ in items], [v for _, v in items], color=cols, height=.62)
    for r, (_, v) in zip(b, items): ax.text(v+.6, r.get_y()+r.get_height()/2, f"{v:.1f}%", va="center", color=INK, fontsize=9)
    ax.set_xlim(0, max(v for _, v in items)*1.18); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    ax.set_title(title, loc="left", color=INK, fontsize=12, fontweight="bold", pad=26)
    if sub: ax.text(0, 1.03, sub, transform=ax.transAxes, color=MUTE, fontsize=8.5)
    fig.tight_layout(); fig.savefig(R/"images"/fn, dpi=160); plt.close(fig)

hbar([(d["category"], d["breach"]*100) for d in k["by_category"]], "SLA breach % by category", "breach_by_category.png",
     "Hardware is the weak spot; password resets are nearly always on time", hi={"Hardware"})
hbar([(d["agent_name"], d["breach"]*100) for d in k["agents"]], "SLA breach % by agent", "breach_by_agent.png",
     "One agent sits far above the rest of the team", hi={"Tara"})
hbar([("Weekday", k["weekend"][0]["breach"]*100), ("Weekend", k["weekend"][1]["breach"]*100)], "Tickets raised on weekends breach far more", "weekend_vs_weekday.png",
     "Same SLA targets, thinner weekend cover", hi={"Weekend"})

# star schema
fig, ax = plt.subplots(figsize=(10, 6.2)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6.2)
def box(x, y, w, h, title, rows, fact=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#eef3ff" if fact else "white", ec=BLUE if fact else MUTE, lw=1.8 if fact else 1.2))
    ax.text(x+w/2, y+h-.28, title, ha="center", va="center", fontweight="bold", color=INK, fontsize=10.5)
    for i, r in enumerate(rows): ax.text(x+.15, y+h-.65-i*.27, r, fontsize=8, color=INK if "PK" in r or "FK" in r else MUTE, family="monospace")
box(3.2, 1.0, 3.6, 4.2, "fact_tickets", ["PK ticket_id", "FK created_date_key", "FK priority", "FK category", "FK agent_id", "   created_at, closed_at", "   status, channel, dept", "   reopen_count, csat", "   resolution_hrs", "   sla_target_hrs", "   sla_breached (0/1)", "   open_age_hrs", "   time_issue"], True)
box(0.2, 3.9, 2.4, 1.9, "dim_date", ["PK date_key", "   full_date, month", "   quarter, day_name", "   is_weekend"])
box(0.2, 0.6, 2.4, 1.7, "dim_priority", ["PK priority", "   priority_rank", "   sla_target_hrs"])
box(7.4, 3.9, 2.4, 1.9, "dim_category", ["PK category_key", "   category"])
box(7.4, 0.6, 2.4, 1.7, "dim_agent", ["PK agent_id", "   agent_name"])
for a, b in [((2.6, 4.8), (3.2, 4.6)), ((2.6, 1.5), (3.2, 2.2)), ((7.4, 4.8), (6.8, 4.4)), ((7.4, 1.5), (6.8, 2.2))]:
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4))
ax.text(5, 5.95, "Help-desk star schema  (one fact, four dimensions)", ha="center", fontsize=13, fontweight="bold", color=INK)
fig.savefig(R/"images/star_schema.png", dpi=160, bbox_inches="tight"); plt.close(fig)
print("ok")
