"""
build_report.py — Day 7: assemble the Final_Report.pdf (15-20 pages).

Builds a professional PDF with reportlab from the artefacts produced across
Days 1-6: data-quality report, cleaning log, SQL results, EDA/advanced
findings, the performance scorecard and the dashboard screenshots.

Output -> reports/Final_Report.pdf
Run    -> python scripts/build_report.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether,
                                PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

# --------------------------------------------------------------------------
# Palette + styles (user preference: Maroon / Navy, Times New Roman family)
# --------------------------------------------------------------------------
MAROON = colors.HexColor("#8F1118")
NAVY = colors.HexColor("#17365D")
GOLD = colors.HexColor("#C8A951")
GREY = colors.HexColor("#555555")
LIGHT = colors.HexColor("#F2F4F7")

ss = getSampleStyleSheet()
BODY = ParagraphStyle("body", parent=ss["BodyText"], fontName="Times-Roman",
                      fontSize=11.5, leading=15.5, alignment=TA_JUSTIFY,
                      spaceAfter=7)
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Times-Bold",
                    fontSize=15, leading=19, textColor=NAVY,
                    spaceBefore=12, spaceAfter=7)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Times-Bold",
                    fontSize=13, leading=17, textColor=MAROON,
                    spaceBefore=9, spaceAfter=5)
TITLE = ParagraphStyle("title", parent=ss["Title"], fontName="Times-Bold",
                       fontSize=26, leading=31, textColor=NAVY,
                       alignment=TA_CENTER, spaceAfter=6)
SUB = ParagraphStyle("sub", parent=ss["Normal"], fontName="Times-Italic",
                     fontSize=14, textColor=MAROON, alignment=TA_CENTER,
                     spaceAfter=4)
CAP = ParagraphStyle("cap", parent=ss["Normal"], fontName="Times-Italic",
                     fontSize=9.5, textColor=GREY, alignment=TA_CENTER,
                     spaceBefore=3, spaceAfter=10)

P = config.PROCESSED_DIR
CH = config.CHARTS_DIR


def img(path: Path, width=440):
    """Return a reportlab Image scaled to *width* points, preserving ratio."""
    if not path.exists():
        return Spacer(1, 1)
    w, h = PILImage.open(path).size
    return Image(str(path), width=width, height=width * h / w)


def read(name, parse=None):
    return pd.read_csv(P / name, parse_dates=parse)


def tbl(data, col_widths=None, font=9, header_bg=NAVY, align="CENTER"):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
        ("FONTSIZE", (0, 0), (-1, -1), font),
        ("ALIGN", (0, 0), (-1, -1), align),
        ("ALIGN", (0, 1), (0, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return t


# --------------------------------------------------------------------------
# Page decorations
# --------------------------------------------------------------------------
def _decorate(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Italic", 8.5)
    canvas.setFillColor(GREY)
    canvas.drawString(2 * cm, 1.1 * cm,
                      "Bluestock Fintech | Mutual Fund Analytics Platform")
    canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Page {doc.page}")
    canvas.setStrokeColor(MAROON)
    canvas.setLineWidth(0.6)
    canvas.line(2 * cm, 1.4 * cm, A4[0] - 2 * cm, 1.4 * cm)
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(str(config.REPORTS_DIR / "Final_Report.pdf"),
                          pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                          topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                          title="Bluestock MF Analytics — Final Report",
                          author="Bluestock Fintech Intern")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="n")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=_decorate)])

    S: list = []          # story
    add = S.append

    # ------------------------------------------------------------------ cover
    add(Spacer(1, 3 * cm))
    add(Paragraph("BLUESTOCK FINTECH", SUB))
    add(Paragraph("Mutual Fund Analytics Platform", TITLE))
    add(Paragraph("End-to-End Data Engineering, ETL Pipeline &amp; "
                  "Interactive Dashboard", SUB))
    add(Spacer(1, 1.2 * cm))
    add(Paragraph("Final Project Report", H1))
    add(Spacer(1, 0.6 * cm))
    meta = [["Company", "Bluestock Fintech Pvt. Ltd."],
            ["Domain", "Mutual Fund / Fintech"],
            ["Project type", "Individual Project (7 working days)"],
            ["Data sources", "AMFI India, mfapi.in, NSE / BSE public data"],
            ["Technologies", "Python, SQL (SQLite), Pandas, Plotly, Matplotlib"],
            ["Scope", "40 schemes · 10 fund houses · 10 datasets · ~87k rows"],
            ["Period covered", "Jan 2022 – May 2026"],
            ["Prepared by", "Intern / Data Analyst — Bluestock Fintech"]]
    add(tbl(meta, col_widths=[4.2 * cm, 11.3 * cm], font=11, align="LEFT"))
    add(Spacer(1, 1.0 * cm))
    add(Paragraph("Mutual fund investments are subject to market risks. All data "
                  "is sourced from publicly available information and this report "
                  "is for educational purposes only; it does not constitute "
                  "investment advice.", CAP))
    add(PageBreak())

    # ------------------------------------------------------------- contents
    add(Paragraph("Table of Contents", H1))
    toc = [
        ["1", "Executive Summary", "3"],
        ["2", "Introduction & Objectives", "4"],
        ["3", "Data Sources & Datasets", "5"],
        ["4", "System Architecture & ETL Pipeline", "7"],
        ["5", "Data Cleaning & Database Design", "8"],
        ["6", "Exploratory Data Analysis", "10"],
        ["7", "Fund Performance & Risk Analytics", "13"],
        ["8", "Advanced Analytics & Risk Metrics", "16"],
        ["9", "Interactive Dashboard", "18"],
        ["10", "Key Findings & Recommendations", "19"],
        ["11", "Limitations & Conclusion", "20"],
    ]
    add(tbl([["#", "Section", "Page"]] + toc,
            col_widths=[1.2 * cm, 13.0 * cm, 1.5 * cm], font=11))
    add(PageBreak())

    # ------------------------------------------------------- 1 exec summary
    add(Paragraph("1. Executive Summary", H1))
    add(Paragraph(
        "This project delivers a complete Mutual Fund Analytics Platform for "
        "Bluestock Fintech. Starting from ten raw AMFI datasets (~87,000 rows "
        "covering 40 schemes across 10 fund houses and the Jan 2022 – May 2026 "
        "window), the project implements an automated ETL pipeline, a normalised "
        "SQL star-schema database, a reproducible EDA and performance-analytics "
        "layer, an advanced risk-analytics module and an interactive four-page "
        "dashboard.", BODY))
    add(Paragraph(
        "The pipeline is fully scriptable end-to-end via <font name='Courier'>"
        "run_pipeline.py</font>, producing a SQLite warehouse of 11 tables and "
        "27 publication-quality charts. Funds are ranked through a transparent "
        "weighted scorecard (3-year CAGR 30%, Sharpe 25%, Alpha 20%, expense "
        "ratio 15%, max-drawdown 10%). <b>Mirae Asset Large Cap Fund</b> leads "
        "the scorecard (86.25/100), followed by ICICI Pru Midcap (82.25) and "
        "Kotak Flexicap (82.0).", BODY))
    add(Paragraph("Headline results", H2))
    fig1 = [
        ["Metric", "Value"],
        ["Schemes / fund houses", "40 / 10"],
        ["NAV observations", "46,000 (Jan 2022 – May 2026)"],
        ["Investor transactions", "32,778"],
        ["SIP inflow (Dec 2025, record)", "Rs. 31,002 crore"],
        ["Industry folios (Dec 2025)", "26.12 crore"],
        ["Top AMC by AUM", "SBI Mutual Fund — Rs. 12.50 lakh crore"],
        ["Best fund scorecard", "Mirae Asset Large Cap Fund (86.25)"],
        ["At-risk SIP investors (6+ SIPs)", "~98% show a >35-day average gap"],
    ]
    add(tbl(fig1, col_widths=[7.0 * cm, 8.5 * cm], font=11, align="LEFT"))

    # ------------------------------------------------- 2 intro & objectives
    add(Paragraph("2. Introduction & Objectives", H1))
    add(Paragraph(
        "Bluestock Fintech aims to democratise investment analytics for retail "
        "and institutional investors in India. The Indian mutual fund industry "
        "now manages over Rs. 81 lakh crore in AUM across 1,908 schemes and "
        "26.12 crore folios, with monthly SIP inflows at an all-time high. This "
        "project builds the data platform that tracks NAV movement, monitors AUM "
        "trends, analyses investor behaviour and scores funds on risk-adjusted "
        "performance.", BODY))
    obj = [
        ["#", "Objective", "Outcome"],
        ["O1", "Build an ETL pipeline from raw AMFI data", "Automated Python scripts"],
        ["O2", "Design a normalised SQL schema for MF data", "11-table star schema"],
        ["O3", "Perform comprehensive EDA on NAV & AUM data", "27 charts + findings"],
        ["O4", "Compute performance & risk metrics per scheme", "Fund scorecard"],
        ["O5", "Build an interactive executive dashboard", "4-page HTML dashboard"],
        ["O6", "Compute advanced risk metrics", "VaR / CVaR / HHI / SIP continuity"],
        ["O7", "Benchmark against Nifty 50 / 100 / BSE SmallCap", "Tracking-error report"],
        ["O8", "Deliver report, deck and clean repo", "PDF · PPTX · README"],
    ]
    add(tbl(obj, col_widths=[1.0 * cm, 8.2 * cm, 6.3 * cm], font=10.5, align="LEFT"))

    # ------------------------------------------------------ 3 data sources
    add(Paragraph("3. Data Sources & Datasets", H1))
    add(Paragraph(
        "Ten tabular datasets were supplied plus six live NAV snapshots fetched "
        "from the public mfapi.in API. All files are staged into "
        "<font name='Courier'>data/raw/</font> with normalised names during "
        "ingestion, then written to <font name='Courier'>data/processed/</font> "
        "after cleaning.", BODY))
    ds = [
        ["#", "Dataset", "Rows", "Cols", "Purpose"],
        ["1", "fund_master", "40", "15", "Scheme master (AMC, category, manager)"],
        ["2", "nav_history", "46,000", "3", "Daily NAV per scheme"],
        ["3", "aum_by_fund_house", "90", "5", "Quarterly AMC AUM"],
        ["4", "monthly_sip_inflows", "48", "6", "Industry SIP inflow trend"],
        ["5", "category_inflows", "144", "3", "Monthly category net flows"],
        ["6", "industry_folio_count", "21", "6", "Folio counts by asset class"],
        ["7", "scheme_performance", "40", "19", "Return / risk metrics per scheme"],
        ["8", "investor_transactions", "32,778", "13", "Investor-level transactions"],
        ["9", "portfolio_holdings", "322", "8", "Scheme stock & sector holdings"],
        ["10", "benchmark_indices", "8,050", "3", "7 benchmark index series"],
    ]
    add(tbl(ds, col_widths=[1.0 * cm, 4.2 * cm, 1.9 * cm, 1.3 * cm, 7.1 * cm],
            font=10, align="LEFT"))
    add(Paragraph(
        "Data-quality validation confirmed zero AMFI-code mismatches across "
        "master, NAV, performance, transaction and holdings tables. Only "
        "monthly_sip_inflows contained nulls (12 leading yoy-growth cells, "
        "recomputed during cleaning); no duplicate rows were found.", BODY))

    # ------------------------------------------------- 4 architecture & ETL
    add(Paragraph("4. System Architecture & ETL Pipeline", H1))
    add(Paragraph(
        "The platform follows a classic layered architecture: "
        "<b>Extract</b> (staging + live API) → <b>Transform</b> (cleaning, "
        "type-casting, derived metrics) → <b>Load</b> (SQLite star schema) → "
        "<b>Serve</b> (EDA, performance analytics, dashboard, report).", BODY))
    arch = [
        ["Layer", "Script(s)", "Output"],
        ["Extract", "data_ingestion.py, live_nav_fetch.py", "data/raw/*.csv"],
        ["Transform", "clean_data.py", "data/processed/*.csv"],
        ["Load", "load_database.py + schema.sql", "bluestock_mf.db"],
        ["Analyse", "eda_analysis.py, compute_metrics.py, advanced_analytics.py",
         "charts, metrics CSVs"],
        ["Serve", "build_dashboard.py, build_report.py, run_queries.py",
         "HTML dashboard, PDF"],
    ]
    add(tbl(arch, col_widths=[2.2 * cm, 8.5 * cm, 4.8 * cm], font=10, align="LEFT"))
    add(Paragraph(
        "A single master script, <font name='Courier'>run_pipeline.py</font>, "
        "orchestrates every stage in order so the whole platform can be rebuilt "
        "with one command.", BODY))
    add(img(CH / "03_aum_growth_by_amc.png"))
    add(Paragraph("Figure 1 — Quarterly AUM growth for the ten largest fund houses.", CAP))

    # ------------------------------------------- 5 cleaning & database design
    add(Paragraph("5. Data Cleaning & Database Design", H1))
    add(Paragraph(
        "Cleaning standardises dtypes, parses dates, reindexes the NAV panel to "
        "a full business-day calendar (forward-filling holidays), removes "
        "non-positive amounts, validates KYC values and re-derives year-on-year "
        "SIP growth. Transaction types are normalised to SIP / Lumpsum / "
        "Redemption; 46,000 NAV rows required zero holiday fills, confirming a "
        "complete panel.", BODY))
    clean = [
        ["Check", "Result"],
        ["NAV rows in / out", "46,000 / 46,000 (0 holiday fills)"],
        ["Transactions in / out", "32,778 / 32,778"],
        ["Negative-Sharpe funds flagged", "0"],
        ["Out-of-range expense ratios", "0"],
        ["Invalid KYC values", "0 (30,146 Verified, 2,632 Pending)"],
        ["Duplicate rows removed", "0"],
    ]
    add(tbl(clean, col_widths=[7.5 * cm, 8.0 * cm], font=10.5, align="LEFT"))
    add(Paragraph("5.1 Star schema", H2))
    add(Paragraph(
        "The warehouse uses two dimensions and nine fact tables. "
        "<font name='Courier'>dim_fund</font> (AMFI code key) and "
        "<font name='Courier'>dim_date</font> (1,297 calendar rows) anchor the "
        "facts; indexed foreign keys keep analytical queries fast.", BODY))
    sch = [["Table", "Type", "Rows", "Grain"],
           ["dim_fund", "Dimension", "40", "Scheme"],
           ["dim_date", "Dimension", "1,297", "Calendar day"],
           ["fact_nav", "Fact", "46,000", "Scheme-day"],
           ["fact_transactions", "Fact", "32,778", "Transaction"],
           ["fact_performance", "Fact", "40", "Scheme"],
           ["fact_portfolio", "Fact", "322", "Scheme-stock"],
           ["fact_aum", "Fact", "90", "AMC-quarter"],
           ["fact_sip_industry", "Fact", "48", "Industry-month"],
           ["fact_category_inflows", "Fact", "144", "Category-month"],
           ["fact_folio_count", "Fact", "21", "Industry-month"],
           ["fact_benchmark", "Fact", "8,050", "Index-day"]]
    add(tbl(sch, col_widths=[4.2 * cm, 2.6 * cm, 2.2 * cm, 6.5 * cm],
            font=10, align="LEFT"))

    # ------------------------------------------------------------- 6 EDA
    add(PageBreak())
    add(Paragraph("6. Exploratory Data Analysis", H1))
    add(Paragraph(
        "Twenty EDA charts were produced (NAV trends, AUM growth, SIP flows, "
        "category heat-maps, folio growth, correlations, demographics and "
        "sector allocation). A representative selection is shown below.", BODY))
    add(img(CH / "01_nav_trends_all_schemes.png"))
    add(Paragraph("Figure 2 — NAV trajectories for the 40 tracked schemes.", CAP))
    add(img(CH / "05_sip_inflow_trend.png"))
    add(Paragraph("Figure 3 — Monthly SIP inflow, Jan 2022 – Dec 2025 (record "
                  "Rs. 31,002 crore).", CAP))
    add(KeepTogether([
        img(CH / "11_age_group_pie.png"),
        Paragraph("Figure 4 — Transaction share by investor age group.", CAP)]))
    add(Paragraph("Key EDA findings", H2))
    eda = [
        "NAV trends up across all schemes over 2022-2026, with a 2023 rally and "
        "two 2024 correction dips; equity NAV growth is 2-3x debt/liquid.",
        "SBI Mutual Fund leads AUM every quarter, peaking at Rs. 12.50 lakh "
        "crore, followed by ICICI Prudential (10.74) and HDFC (9.30).",
        "Monthly SIP inflow nearly tripled, from ~Rs. 11,500 crore (2022) to a "
        "record Rs. 31,002 crore (Dec 2025).",
        "Active SIP accounts grew from 4.91 crore to 9.35 crore; total folios "
        "doubled from 13.26 crore to 26.12 crore.",
        "Small/mid-cap and sectoral categories attract the largest net inflows, "
        "while large-cap and ELSS see occasional monthly outflows.",
        "The 26-35 age band dominates transactions; average SIP tickets are "
        "similar across ages (Rs. 10.9k – 11.6k), rising slightly with age.",
        "T30 cities contribute the majority of invested value, with growing B30 "
        "participation.",
        "The 10 largest funds are highly correlated (~0.85-0.95), indicating "
        "limited diversification among large-cap equity funds.",
    ]
    for i, f in enumerate(eda, 1):
        add(Paragraph(f"<b>{i}.</b> {f}", BODY))

    # ---------------------------------------------- 7 performance & risk
    add(PageBreak())
    add(Paragraph("7. Fund Performance & Risk Analytics", H1))
    add(Paragraph(
        "Daily returns are annualised on a 252-trading-day basis with a 6.5% "
        "risk-free rate. CAGR is computed for 1/3/5-year windows; Sharpe and "
        "Sortino measure risk-adjusted return; Alpha and Beta come from an OLS "
        "regression against the NIFTY 100; maximum drawdown captures peak-to-"
        "trough loss; tracking error measures active risk vs benchmark.", BODY))
    sc = read("fund_scorecard.csv").sort_values("score_rank").head(15)
    rows = [["#", "Scheme", "Cat", "Score", "3yr CAGR", "Sharpe", "Alpha", "MaxDD"]]
    for _, r in sc.iterrows():
        rows.append([int(r["score_rank"]), str(r["scheme_name"])[:38], r["category"],
                     f"{r['score']:.1f}", f"{r['cagr_3yr']*100:.1f}%",
                     f"{r['sharpe_ratio']:.2f}", f"{r['alpha']:.3f}",
                     f"{r['max_drawdown']*100:.1f}%"])
    add(Paragraph("7.1 Fund scorecard (top 15)", H2))
    add(tbl(rows, col_widths=[0.9 * cm, 6.4 * cm, 1.6 * cm, 1.6 * cm, 1.7 * cm,
                              1.4 * cm, 1.4 * cm, 1.5 * cm], font=9, align="LEFT"))
    add(Paragraph(
        "The scorecard blends 3-year CAGR (30%), Sharpe (25%), Alpha (20%), "
        "inverse expense ratio (15%) and inverse max-drawdown (10%). Mirae "
        "Asset Large Cap Fund tops the ranking on the strength of a 32.6% 3-year "
        "CAGR and the shallowest drawdown among top performers.", BODY))
    add(img(CH / "23_fund_scorecard_top15.png"))
    add(Paragraph("Figure 5 — Weighted scorecard, top 15 schemes.", CAP))
    add(img(CH / "22_risk_return_bubble.png"))
    add(Paragraph("Figure 6 — Risk-return map (bubble size = AUM; colour = Sharpe).", CAP))
    add(img(CH / "21_benchmark_comparison.png"))
    add(Paragraph("Figure 7 — Fund vs benchmark performance (indexed).", CAP))
    add(Paragraph(
        "Tracking error ranges from ~12.9% (liquid funds) to ~29% (small-cap "
        "funds), consistent with the active-risk profile of each category.", BODY))

    # -------------------------------------------------- 8 advanced analytics
    add(PageBreak())
    add(Paragraph("8. Advanced Analytics & Risk Metrics", H1))
    add(Paragraph(
        "Day 6 extends the analytics with tail-risk (VaR/CVaR), rolling Sharpe, "
        "investor-cohort analysis, SIP-continuity screening and sector "
        "concentration (HHI).", BODY))
    add(Paragraph("8.1 Value at Risk (95%, daily)", H2))
    var = read("var_cvar_report.csv").sort_values("var_95_pct").head(10)
    vrows = [["Scheme", "Category", "VaR 95%", "CVaR 95%"]]
    for _, r in var.iterrows():
        vrows.append([str(r["scheme_name"])[:36], r["category"],
                      f"{r['var_95_pct']:.2f}%", f"{r['cvar_95_pct']:.2f}%"])
    add(tbl(vrows, col_widths=[7.4 * cm, 2.4 * cm, 2.8 * cm, 2.9 * cm],
            font=9.5, align="LEFT"))
    add(Paragraph(
        "Diversified equity funds sit near -1.3% to -1.8% daily VaR; small-cap "
        "funds post the deepest VaR (~-2.5% to -2.7%) and CVaR, while liquid "
        "funds are near zero. Tail risk scales directly with equity exposure.", BODY))
    add(img(CH / "25_rolling_sharpe.png"))
    add(Paragraph("Figure 8 — Rolling 90-day Sharpe; regime-dependent, negative "
                  "through the 2024 correction.", CAP))
    add(img(CH / "27_sector_hhi.png"))
    add(Paragraph("Figure 9 — Sector concentration (HHI) by scheme. Funds above "
                  "2,500 are concentrated.", CAP))
    add(Paragraph("8.2 Other advanced insights", H2))
    adv = [
        "Rolling 90-day Sharpe swings widely and turns negative in the 2024 "
        "correction, recovering strongly afterwards.",
        "Newer (2025) cohorts invest a larger average SIP ticket than the 2024 "
        "cohort — rising retail confidence.",
        "Among investors with 6+ SIPs, ~98% show an average contribution gap "
        "above 35 days, a leading indicator of SIP discontinuation.",
        "Sector concentration varies sharply: bank/IT-heavy funds exceed HHI "
        "2,500 (e.g. Axis Bluechip 2,968) while flexi-cap funds stay below 1,400.",
    ]
    for i, f in enumerate(adv, 1):
        add(Paragraph(f"<b>{i}.</b> {f}", BODY))
    add(Paragraph(
        "A rule-based recommender maps an investor's risk appetite (Low / "
        "Moderate / High) to SEBI risk grades and returns the top-3 funds by "
        "Sharpe within the matching grade.", BODY))

    # -------------------------------------------------------- 9 dashboard
    add(PageBreak())
    add(Paragraph("9. Interactive Dashboard", H1))
    add(Paragraph(
        "Because Power BI and Tableau cannot be scripted headlessly, the project "
        "ships an equivalent self-contained, interactive HTML dashboard "
        "(<font name='Courier'>dashboard/bluestock_mf_dashboard.html</font>) with "
        "four pages, KPI cards, hover tooltips and tab navigation. Screenshots "
        "of all four pages are shown below.", BODY))
    add(img(CH / "dashboard_p1.png", 430))
    add(Paragraph("Figure 10 — Page 1: Industry Overview (AUM trends & KPI cards).", CAP))
    add(img(CH / "dashboard_p2.png", 430))
    add(Paragraph("Figure 11 — Page 2: Fund Performance (risk-return map, "
                  "scorecard table, index comparison).", CAP))
    add(img(CH / "dashboard_p3.png", 430))
    add(Paragraph("Figure 12 — Page 3: Investor Analytics (geography, mix, "
                  "demographics, volume).", CAP))
    add(img(CH / "dashboard_p4.png", 430))
    add(Paragraph("Figure 13 — Page 4: SIP & Market Trends (SIP vs NIFTY 50, "
                  "category heat-map, top categories).", CAP))

    # ------------------------------------------ 10 findings & recommendations
    add(PageBreak())
    add(Paragraph("10. Key Findings & Recommendations", H1))
    add(Paragraph("10.1 Key findings", H2))
    find = [
        "The industry is in a structural growth phase: SIP inflows and folios "
        "roughly doubled over the study window.",
        "Risk-adjusted performance is regime-dependent; 2024 drawdowns "
        "temporarily pushed rolling Sharpe negative.",
        "Diversification across large-cap equity funds is limited (pairwise "
        "correlation ~0.85-0.95).",
        "Small/mid-cap funds offer higher returns but materially deeper tail "
        "risk (VaR to -2.7%) and drawdowns (>25%).",
        "Direct plans consistently show lower expense ratios, improving net "
        "scorecard outcomes.",
        "SIP continuity is a real retention risk: ~98% of 6+ SIP investors "
        "show an average gap above 35 days.",
    ]
    for i, f in enumerate(find, 1):
        add(Paragraph(f"<b>{i}.</b> {f}", BODY))
    add(Paragraph("10.2 Recommendations", H2))
    rec = [
        "Promote diversified flexi-cap and index funds for first-time investors "
        "to balance return and tail risk.",
        "Surface a SIP-continuity nudge: flag accounts whose average gap exceeds "
        "35 days for re-engagement.",
        "Steer cost-sensitive investors toward Direct plans, given the clear "
        "expense advantage.",
        "Warn small/mid-cap investors of peak drawdowns above 25% and pair them "
        "with goal-based horizons.",
        "Monitor sector-HHI to flag over-concentrated portfolios for "
        "rebalancing.",
    ]
    for i, f in enumerate(rec, 1):
        add(Paragraph(f"<b>{i}.</b> {f}", BODY))

    # ---------------------------------------------- 11 limitations & conclusion
    add(Paragraph("11. Limitations & Conclusion", H1))
    add(Paragraph("11.1 Limitations", H2))
    lim = [
        "The dataset covers 40 schemes (a curated subset of the industry), so "
        "aggregate figures are indicative, not exhaustive.",
        "Benchmark comparison uses NIFTY 100 for Alpha/Beta; other benchmarks "
        "are shown for context only.",
        "SIP-continuity uses transaction gaps as a proxy; no redemption-intent "
        "or mandate-failure data is available.",
        "Portfolio holdings are a single dated snapshot, limiting time-series "
        "sector analysis.",
        "Risk-free rate is held constant at 6.5% across the full window.",
    ]
    for i, f in enumerate(lim, 1):
        add(Paragraph(f"<b>{i}.</b> {f}", BODY))
    add(Paragraph("11.2 Conclusion", H2))
    add(Paragraph(
        "The platform demonstrates a complete, reproducible data-engineering and "
        "analytics workflow: raw AMFI files are ingested, cleaned, loaded into a "
        "normalised star schema, analysed through EDA and risk-adjusted "
        "performance metrics, and presented via an interactive dashboard and a "
        "transparent fund scorecard. All eight project objectives are met, and "
        "the codebase is organised, documented and routable through a single "
        "master pipeline script.", BODY))

    doc.build(S)
    print(f"[OK] Report written -> {config.REPORTS_DIR / 'Final_Report.pdf'}")


if __name__ == "__main__":
    build()
