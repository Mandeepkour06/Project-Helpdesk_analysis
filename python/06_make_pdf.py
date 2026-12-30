"""Step 6 - build the PDF project report from the same numbers the pipeline produced."""
import json, pandas as pd
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak, NextPageTemplate, KeepTogether)
R = Path(__file__).resolve().parents[1]; K = json.load(open(R/"docs/kpis.json")); DQ = pd.read_csv(R/"docs/dq_log.csv")
INK, MUTE, BLUE, RED, AMB, GRN, LINE, SOFT = [colors.HexColor(c) for c in ("#1f2a44", "#6b7890", "#2f6fed", "#e5484d", "#f0a020", "#2aa876", "#e3e8f1", "#f3f6fc")]
W, H = A4; M = 18*mm
st = lambda n, **k: ParagraphStyle(n, fontName=k.pop("f", "Helvetica"), textColor=k.pop("c", INK), **k)
body = st("b", fontSize=10, leading=15, spaceAfter=6); small = st("s", fontSize=8.5, leading=12, c=MUTE)
h1 = st("h1", f="Helvetica-Bold", fontSize=20, leading=24, spaceAfter=4); h2 = st("h2", f="Helvetica-Bold", fontSize=12.5, leading=16, spaceBefore=10, spaceAfter=4)
kick = st("k", f="Helvetica-Bold", fontSize=8.5, c=BLUE, spaceAfter=2, leading=11)
cell = st("c", fontSize=9, leading=12); cellb = st("cb", f="Helvetica-Bold", fontSize=9, leading=12)
P = lambda t, s=body: Paragraph(t, s)

def cover(c, d):
    c.saveState(); c.setFillColor(colors.HexColor("#101a3a")); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(BLUE); c.rect(0, H*.42, W, H*.58, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#6d5ae6")); c.circle(W-30*mm, H-40*mm, 60*mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#ffffff")); c.setFont("Helvetica-Bold", 9); c.drawString(M, H-30*mm, "PROJECT 27   |   DATA ANALYST PORTFOLIO")
    c.setFont("Helvetica-Bold", 34); c.drawString(M, H-78*mm, "IT Help-Desk"); c.drawString(M, H-92*mm, "Ticket Analysis")
    c.setFont("Helvetica", 13); c.setFillColor(colors.HexColor("#dfe8ff"))
    c.drawString(M, H-108*mm, "Resolution time, SLA breaches and where the help-desk"); c.drawString(M, H-115*mm, "is missing its promises.")
    for i, (v, l) in enumerate([("5,200", "tickets analysed"), ("31.5%", "miss their SLA"), ("30.1 h", "avg resolution"), ("27", "open tickets past SLA")]):
        x = M + i*43*mm; c.setFillColor(colors.HexColor("#22336b")); c.roundRect(x, 70*mm, 40*mm, 26*mm, 4*mm, fill=1, stroke=0)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 17); c.drawString(x+4*mm, 84*mm, v)
        c.setFont("Helvetica", 8); c.setFillColor(colors.HexColor("#b9c6ea")); c.drawString(x+4*mm, 76*mm, l)
    c.setFillColor(colors.HexColor("#b9c6ea")); c.setFont("Helvetica", 10)
    c.drawString(M, 40*mm, "Python  |  Oracle SQL  |  Power BI"); c.drawString(M, 33*mm, "Data period: Jan - Dec 2025   |   Data is synthetic, built for learning")
    c.restoreState()
def page(c, d):
    c.saveState(); c.setFillColor(BLUE); c.rect(0, H-4*mm, W, 4*mm, fill=1, stroke=0)
    c.setFont("Helvetica", 8); c.setFillColor(MUTE); c.drawString(M, 10*mm, "Project 27  -  IT Help-Desk Ticket Analysis"); c.drawRightString(W-M, 10*mm, f"Page {d.page}")
    c.setStrokeColor(LINE); c.line(M, 14*mm, W-M, 14*mm); c.restoreState()

doc = BaseDocTemplate(str(R/"report/Project27_Report.pdf"), pagesize=A4, title="Project 27 - IT Help-Desk Ticket Analysis", author="Data Analyst Project")
fr = Frame(M, 20*mm, W-2*M, H-36*mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover", [Frame(0, 0, 1, 1)], onPage=cover), PageTemplate("page", [fr], onPage=page)])

def tbl(rows, widths, head=True, zebra=True, extra=()):
    t = Table(rows, colWidths=widths, repeatRows=1 if head else 0)
    s = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
         ("LINEBELOW", (0, 0), (-1, -1), .4, LINE)]
    if head: s += [("BACKGROUND", (0, 0), (-1, 0), INK), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
    if zebra: s += [("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT])]
    t.setStyle(TableStyle(s + list(extra))); return t
hd = lambda *a: [Paragraph(f'<font color="white"><b>{x}</b></font>', cell) for x in a]
img = lambda f, w: Image(str(R/"images"/f), width=w, height=w*(lambda i: i.imageHeight/i.imageWidth)(Image(str(R/"images"/f))))
def kcard(v, l, col=INK):
    return Table([[Paragraph(f'<font size="19" color="{col.hexval().replace("0x","#")}"><b>{v}</b></font>', cell)], [Paragraph(l, small)]], colWidths=[40*mm],
                 style=[("BOX", (0, 0), (-1, -1), .6, LINE), ("BACKGROUND", (0, 0), (-1, -1), SOFT), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6)])

k = K["kpi"]; S = []
S += [NextPageTemplate("page"), PageBreak()]
# ---- page 2: brief + KPIs
S += [P("THE BRIEF", kick), P("What are we trying to find out?", h1),
      P("A mid-sized company runs one IT help-desk with twelve agents. Every ticket carries a promise: <i>we will fix it within X hours</i>. "
        "Management feels things are slow but cannot say <b>where</b>, <b>when</b> or <b>for whom</b>. This project turns a year of tickets into answers.")]
S += [tbl([hd("Question", "How we answer it"),
           [P("How long do tickets take and how often is the SLA missed?", cell), P("Resolution hours and SLA breach % on every timed ticket", cell)],
           [P("Is the problem spread evenly?", cell), P("Slice by priority, category, agent, channel, department, weekday and hour", cell)],
           [P("How big and how late is the open backlog?", cell), P("Open ticket age compared with its SLA target", cell)],
           [P("Can we trust the data?", cell), P("Documented cleaning rules plus two independent verification checks", cell)]], [75*mm, 99*mm]), Spacer(1, 10)]
S += [P("Headline numbers", h2),
      Table([[kcard("5,200", "tickets (after de-duplication)"), kcard("30.1 h", "avg resolution (median 15.1 h)"), kcard("31.5%", "SLA breach rate", RED), kcard("27", "open tickets past SLA", RED)]],
            colWidths=[43.5*mm]*4, style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]),
      Spacer(1, 4), Table([[kcard("6.7%", "tickets reopened"), kcard("3.89 / 5", "avg satisfaction (55% respond)", GRN), kcard("5,079", "tickets with valid timing"), kcard("48", "tickets still open (1 Jan 2026)")]],
            colWidths=[43.5*mm]*4, style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 3)])]
S += [P("SLA targets and rules", h2),
      tbl([hd("Priority", "Target", "Breach rate", "Avg hours")] + [[x["priority"], f'{ {"Critical":4,"High":8,"Medium":24,"Low":72}[x["priority"]] } h', f'{x["breach"]*100:.1f}%', f'{x["avg"]:.1f}'] for x in K["by_priority"]], [40*mm, 40*mm, 47*mm, 47*mm]),
      Spacer(1, 6),
      P("<b>Design choices, stated openly:</b> the clock runs on calendar hours (the export has no shift calendar). Tickets with no close time, or closed before they were created, "
        "stay in the volume counts but are excluded from time and SLA figures; they are never guessed. Reopened tickets keep their reopen count and are measured separately.", body)]
# ---- page 3: model
S += [PageBreak(), P("DATA MODEL", kick), P("A star schema: one fact, four dimensions", h1),
      P("One row per ticket in the middle, small lookup tables around it. Every relationship is one-to-many, which keeps Power BI simple and the SQL readable."),
      img("star_schema.png", W-2*M), Spacer(1, 6),
      tbl([hd("Table", "Grain", "Rows"), ["fact_tickets", "one ticket", "5,200"], ["dim_date", "one calendar day of 2025", "365"], ["dim_priority", "one priority + SLA target", "4"],
           ["dim_category", "one category (incl. Uncategorised)", "7"], ["dim_agent", "one agent", "12"]], [45*mm, 100*mm, 29*mm]),
      P("The pipeline", h2),
      tbl([hd("Step", "Tool", "Output"), ["Generate raw export", "Python", "5,265 dirty rows"], ["Clean and derive KPIs", "Python (pandas)", "clean CSVs + data-quality log"],
           ["Create tables and load", "Oracle SQL / SQL*Loader", "star schema in the database"], ["Analyse", "11 SQL queries, views, PL/SQL", "KPI results"],
           ["Verify", "Python vs SQL, 20 hand-timed tickets", "all checks pass"], ["Present", "Power BI / HTML dashboard", "interactive SLA dashboard"]], [50*mm, 62*mm, 62*mm])]
# ---- page 4: DQ
rule_rows = [[r.rule, Paragraph(r.issue, cell), f"{r.rows_affected:,}"] for r in DQ.itertuples() if r.rule not in ("R0", "R6", "R7")]
S += [PageBreak(), P("DATA QUALITY", kick), P("What was wrong with the raw export", h1),
      P("The raw file held <b>5,265 rows</b>. After cleaning, <b>5,200 tickets</b> remain and <b>5,079</b> can be timed. Every fix is counted by the cleaning script, not estimated."),
      tbl([hd("Rule", "What we found", "Rows")] + rule_rows, [18*mm, 130*mm, 26*mm]), Spacer(1, 8),
      P("What was done about it", h2),
      tbl([hd("Problem", "Treatment", "Why"),
           [P("Duplicates", cell), P("Keep first occurrence", cell), P("A ticket is counted once", cell)],
           [P("Mixed date formats", cell), P("Two explicit formats; script stops on any failure", cell), P("Letting a library guess makes 01-02 ambiguous", cell)],
           [P("Priority / category variants", cell), P("Mapped to the standard lists", cell), P("Otherwise SLA targets cannot be applied", cell)],
           [P("Missing category", cell), P("Labelled Uncategorised", cell), P("Hiding them would understate volume", cell)],
           [P("No close time / close before create", cell), P("Kept in volume, excluded from time and SLA KPIs", cell), P("No honest way to time them", cell)]], [45*mm, 66*mm, 63*mm]),
      Spacer(1, 6), P("<b>Net effect:</b> 121 of 5,200 tickets (2.3%) are outside resolution and SLA figures: 73 untimed and 48 still open. They remain visible on the dashboard so someone can chase the source system.", body)]
# ---- page 5: insights 1
S += [PageBreak(), P("INSIGHTS", kick), P("Where the SLA is being missed", h1),
      P("Across 5,079 timed tickets the average resolution is <b>30.1 hours</b>, but the median is only <b>15.1</b>, so a minority of slow tickets drags the average up. "
        "<b>31.5%</b> of tickets miss their SLA, nearly one in three."),
      P("1. Hardware is the biggest problem", h2),
      P("Hardware tickets breach <b>55.4%</b> of the time and average 51 hours. They are about 15% of volume but cause <b>27%</b> of all breaches. Network follows at 43.6%, "
        "while password and access requests (the biggest category) breach only 10.6%. <i>Likely cause, to be confirmed with the team:</i> fixes that need parts or a site visit do not fit a calendar-hours SLA."),
      img("breach_by_category.png", 130*mm),
      P("2. The most urgent tickets are missed most often", h2),
      P("Breach rate by priority: Critical <b>37.3%</b>, High 35.1%, Medium 30.6%, Low 29.3%. It should run the other way. Critical tickets cluster in Network and Security, "
        "which are slow categories, so urgency is not turning into speed.")]
# ---- page 6: insights 2
S += [PageBreak(), P("3. Weekend tickets are in trouble", h2),
      P("Only 7% of tickets arrive at weekends, yet they take <b>53 hours</b> on average (weekdays 28) and breach <b>48.7%</b> of the time (weekdays 30.2%). Same targets, thinner cover."),
      img("weekend_vs_weekday.png", 120*mm),
      P("4. One agent stands out", h2),
      P("Tara's breach rate is <b>51.3%</b> against a team range of about 20-35%. She holds 13% of all breaches from 8% of the volume. Without her the team rate would be 29.8%. "
        "The data cannot say which tickets she was assigned, so this reads as a workload or skills question before it is a performance one."),
      img("breach_by_agent.png", 120*mm),
      KeepTogether([P("5. Reopens, satisfaction and the backlog", h2),
      tbl([hd("Signal", "Finding"),
           [P("Reopen rate", cell), P("6.7% overall, spread evenly across categories (5.8% to 7.5%), so it looks like a general habit, not one weak area", cell)],
           [P("Satisfaction", cell), P("CSAT 3.93 when SLA met vs 3.83 when breached; 3.90 vs 3.79 for reopened tickets. Small but consistent", cell)],
           [P("Open backlog", cell), P("48 open tickets on 1 Jan 2026; <b>27 already past SLA</b>, including 1 Critical and 10 of the 12 High-priority tickets", cell)]], [32*mm, 142*mm])])]
# ---- page 7: recs + verification
S += [PageBreak(), P("ACTIONS", kick), P("Recommendations", h1),
      tbl([hd("#", "Recommendation", "Addresses"),
           ["1", P("Review the hardware workflow (parts stock, site visits) or give hardware its own SLA", cell), "Hardware 55% breach"],
           ["2", P("Escalate any Critical ticket that reaches 75% of its SLA window", cell), "Critical 37% breach"],
           ["3", P("Agree weekend on-call cover, or publish a weekend SLA", cell), "Weekend 49% breach"],
           ["4", P("Review ticket assignment for the slowest agent before drawing conclusions about people", cell), "Agent 51% breach"],
           ["5", P("Block blank close times and close-before-create entries at the source system", cell), "73 untimed tickets"]], [10*mm, 107*mm, 57*mm]),
      P("How the numbers were verified", h2),
      tbl([hd("Check", "Result"),
           [P("Python (pandas) vs SQL: total, timed count, average, breach %, reopen %, CSAT", cell), P('<font color="#2aa876"><b>PASS</b></font>', cell)],
           [P("Breach % per priority, Python vs SQL", cell), P('<font color="#2aa876"><b>PASS</b></font>', cell)],
           [P("Timestamp audit: re-derived resolution hours match the stored column", cell), P('<font color="#2aa876"><b>PASS</b></font> (0 mismatches)', cell)],
           [P("20 tickets re-timed from the raw file by a separate code path (tolerance 0.01 h)", cell), P('<font color="#2aa876"><b>PASS</b></font> (20 of 20)', cell)]], [137*mm, 37*mm]),
      P("Honest limits", h2),
      P("<b>The data is synthetic.</b> It was generated with a fixed seed and realistic patterns, so the numbers illustrate the method and are not findings about a real company. "
        "<b>The Oracle SQL has not been run on a real Oracle instance</b>; its logic was verified on SQLite with matching results. CSAT exists for only about 55% of tickets, "
        "and a calendar-hours SLA overstates breaches for tickets raised late on a Friday."),
      P("Deliverables in the project folder", h2),
      tbl([hd("Item", "Where"), ["Python scripts (generate, clean, verify, charts, dashboard)", "python/"], ["Oracle DDL, loader, 11 queries, views, PL/SQL", "sql/"],
           ["Interactive dashboard (5 tabs, 7 slicers)", "dashboard/helpdesk_dashboard.html"], ["DAX measures, theme and Power BI build guide", "powerbi/ and docs/05"],
           ["Data-quality, insights, test-case and verification documents", "docs/"]], [110*mm, 64*mm])]
doc.build(S); print("ok")
