"""
build_presentation.py — Day 7: create the 12-slide presentation deck.

Slide plan (per the project brief):
  1 Title        2 Problem & Objective   3 Data Sources     4 Architecture
  5-6 EDA Highlights        7-8 Performance Metrics
  9-10 Dashboard Screenshots  11 Key Findings   12 Thank You

Output -> reports/Bluestock_MF_Presentation.pptx
Run    -> python scripts/build_presentation.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

CH = config.CHARTS_DIR
NAVY = RGBColor(0x17, 0x36, 0x5D)
MAROON = RGBColor(0x8F, 0x11, 0x18)
GOLD = RGBColor(0xC8, 0xA9, 0x51)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x22, 0x22, 0x22)

SW, SH = Inches(13.333), Inches(7.5)


def _blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def _bar(slide, height=Inches(1.0), color=NAVY):
    bx = slide.shapes.add_shape(1, 0, 0, SW, height)
    bx.fill.solid(); bx.fill.fore_color.rgb = color
    bx.line.fill.background()
    bx.shadow.inherit = False
    tf = bx.text_frame
    tf.margin_left = Inches(0.5); tf.margin_top = Inches(0.12)
    return tf


def title_slide(prs, title, subtitle):
    s = _blank(prs)
    bg = s.shapes.add_shape(1, 0, 0, SW, SH)
    bg.fill.solid(); bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background(); bg.shadow.inherit = False
    accent = s.shapes.add_shape(1, 0, Inches(3.05), SW, Inches(0.10))
    accent.fill.solid(); accent.fill.fore_color.rgb = GOLD
    accent.line.fill.background(); accent.shadow.inherit = False

    tb = s.shapes.add_textbox(Inches(0.8), Inches(2.05), SW - Inches(1.6), Inches(1.0))
    p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = title
    r.font.size = Pt(40); r.font.bold = True; r.font.color.rgb = WHITE
    sb = s.shapes.add_textbox(Inches(0.8), Inches(3.35), SW - Inches(1.6), Inches(1.0))
    p = sb.text_frame.paragraphs[0]
    r = p.add_run(); r.text = subtitle
    r.font.size = Pt(18); r.font.color.rgb = GOLD; r.font.italic = True
    foot = s.shapes.add_textbox(Inches(0.8), Inches(6.5), SW - Inches(1.6), Inches(0.5))
    p = foot.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Bluestock Fintech Pvt. Ltd.  |  Mutual Fund Analytics Platform  |  2026"
    r.font.size = Pt(12); r.font.color.rgb = WHITE; r.font.italic = True
    return s


def header(slide, title, num):
    bar = slide.shapes.add_shape(1, 0, 0, SW, Inches(1.05))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background(); bar.shadow.inherit = False
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.18), SW - Inches(2.0), Inches(0.7))
    p = tb.text_frame.paragraphs[0]
    r = p.add_run(); r.text = title
    r.font.size = Pt(26); r.font.bold = True; r.font.color.rgb = WHITE
    nb = slide.shapes.add_textbox(SW - Inches(1.3), Inches(0.22), Inches(1.0), Inches(0.6))
    p = nb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
    r = p.add_run(); r.text = f"{num:02d}"
    r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = GOLD


def bullets(prs, title, items, num, top=Inches(1.35)):
    s = _blank(prs); header(s, title, num)
    tb = s.shapes.add_textbox(Inches(0.7), top, SW - Inches(1.4), SH - top - Inches(0.5))
    tf = tb.text_frame; tf.word_wrap = True
    for i, (head, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        rb = p.add_run(); rb.text = "▪  " + head
        rb.font.size = Pt(18); rb.font.bold = True; rb.font.color.rgb = MAROON
        if body:
            r2 = p.add_run(); r2.text = " — " + body
            r2.font.size = Pt(16); r2.font.color.rgb = DARK
    return s


def image_slide(prs, title, img_path, num, caption="", width=Inches(9.6)):
    s = _blank(prs); header(s, title, num)
    if img_path.exists():
        from PIL import Image as PILImage
        w, h = PILImage.open(img_path).size
        height = Emu(int(width * h / w))
        if height > SH - Inches(1.9):
            height = SH - Inches(1.9)
            width = Emu(int(height * w / h))
        s.shapes.add_picture(str(img_path), int((SW - width) / 2),
                             Inches(1.35), width=width, height=height)
    if caption:
        cb = s.shapes.add_textbox(Inches(0.7), SH - Inches(0.62), SW - Inches(1.4), Inches(0.4))
        p = cb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = caption
        r.font.size = Pt(12); r.font.italic = True; r.font.color.rgb = MAROON
    return s


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = SW, SH

    # 1 ---------------------------------------------------------------- title
    title_slide(prs, "Mutual Fund Analytics Platform",
                "End-to-End Data Engineering, ETL Pipeline & Interactive Dashboard")

    # 2 ---------------------------------------------------- problem & objective
    bullets(prs, "Problem & Objective", [
        ("Problem", "Retail investors lack a consolidated view of NAV movement, "
                    "AUM trends, risk-adjusted performance and investor behaviour."),
        ("Goal", "Build a full-stack analytics platform: ETL → SQL warehouse → "
                 "metrics → dashboard → report."),
        ("Scope", "40 schemes · 10 fund houses · 10 datasets · ~87k rows · "
                  "Jan 2022 – May 2026."),
        ("Outcome", "Automated pipeline, 11-table star schema, 27 charts, "
                    "interactive dashboard and a transparent fund scorecard."),
    ], 2)

    # 3 ---------------------------------------------------------- data sources
    bullets(prs, "Data Sources & Datasets", [
        ("AMFI India (public)", "fund master, NAV history, AUM, SIP inflows, "
                                "folios, transactions, holdings."),
        ("mfapi.in (live API)", "6 live NAV snapshots fetched at run time."),
        ("NSE / BSE (public)", "7 benchmark index series (Nifty 50/100/500, "
                               "BSE SmallCap, CRISIL Gilt/Liquid)."),
        ("10 datasets · ~87k rows", "46,000 NAV records and 32,778 investor "
                                    "transactions across 40 schemes."),
    ], 3)

    # 4 --------------------------------------------------------- architecture
    bullets(prs, "System Architecture & ETL", [
        ("Extract", "data_ingestion.py stages raw files; live_nav_fetch.py pulls "
                    "live NAVs from mfapi.in."),
        ("Transform", "clean_data.py standardises types, dates and derived "
                      "metrics; 10 clean CSVs."),
        ("Load", "load_database.py + schema.sql build the SQLite star schema "
                 "(2 dims + 9 facts)."),
        ("Serve", "EDA, performance analytics, advanced risk metrics, Plotly "
                  "dashboard and PDF report."),
        ("Orchestration", "Single master script: python run_pipeline.py."),
    ], 4)

    # 5 ------------------------------------------------------- EDA highlights 1
    bullets(prs, "EDA Highlights (1/2)", [
        ("NAV uptrend", "All 40 schemes trend up 2022-2026 with a 2023 rally and "
                        "2024 corrections."),
        ("AUM leaders", "SBI MF Rs. 12.50 L Cr, ICICI Pru Rs. 10.74 L Cr, "
                        "HDFC MF Rs. 9.30 L Cr."),
        ("SIP surge", "Monthly SIP inflow nearly tripled to a record "
                      "Rs. 31,002 Cr (Dec 2025)."),
        ("Folio growth", "Total folios doubled from 13.26 Cr to 26.12 Cr."),
    ], 5)

    # 6 ------------------------------------------------------- EDA highlights 2
    image_slide(prs, "EDA Highlights (2/2)", CH / "05_sip_inflow_trend.png", 6,
                "Monthly SIP inflow — sustained structural growth.")

    # 7 -------------------------------------------------- performance metrics 1
    bullets(prs, "Performance Metrics (1/2)", [
        ("Metrics", "CAGR (1/3/5 yr), Sharpe, Sortino, Alpha/Beta, max drawdown, "
                    "tracking error."),
        ("Method", "252 trading-day annualisation; risk-free rate 6.5%; "
                   "Alpha/Beta via OLS vs NIFTY 100."),
        ("Scorecard", "30% 3yr CAGR + 25% Sharpe + 20% Alpha + 15% expense + "
                      "10% drawdown."),
        ("Top funds", "Mirae Asset Large Cap (86.25), ICICI Pru Midcap (82.25), "
                      "Kotak Flexicap (82.0)."),
    ], 7)

    # 8 -------------------------------------------------- performance metrics 2
    image_slide(prs, "Performance Metrics (2/2)", CH / "23_fund_scorecard_top15.png",
                8, "Weighted fund scorecard — top 15 schemes.")

    # 9 ---------------------------------------------------- dashboard shot 1-2
    image_slide(prs, "Dashboard — Industry & Performance", CH / "dashboard_p1.png",
                9, "Page 1: Industry Overview  ·  Page 2: Fund Performance.")

    # 10 --------------------------------------------------- dashboard shot 3-4
    image_slide(prs, "Dashboard — Investors & SIP Trends", CH / "dashboard_p3.png",
                10, "Page 3: Investor Analytics  ·  Page 4: SIP & Market Trends.")

    # 11 ------------------------------------------------------------ key findings
    bullets(prs, "Key Findings & Recommendations", [
        ("Structural growth", "SIP inflows and folios roughly doubled over the "
                              "study window."),
        ("Risk regimes", "Rolling 90-day Sharpe turns negative in the 2024 "
                         "correction then recovers."),
        ("Tail risk", "Small/mid-cap funds carry deeper VaR (to -2.7%) and >25% "
                      "drawdowns."),
        ("Retention risk", "~98% of 6+ SIP investors show an average gap >35 days."),
        ("Recommendation", "Promote flexi-cap/index funds, flag at-risk SIPs, "
                           "steer to Direct plans."),
    ], 11)

    # 12 ---------------------------------------------------------------- thanks
    title_slide(prs, "Thank You",
                "Questions & Discussion  |  Bluestock Fintech — Mutual Fund Analytics")

    out = config.REPORTS_DIR / "Bluestock_MF_Presentation.pptx"
    prs.save(str(out))
    print(f"[OK] Presentation written -> {out}")


if __name__ == "__main__":
    build()
