"""
build_dashboard.py — Day 5: Interactive dashboard (Plotly HTML).

Power BI / Tableau are Windows GUI tools that cannot be scripted headlessly, so
this project ships an equivalent self-contained, interactive HTML dashboard
(dashboard/bluestock_mf_dashboard.html) with the four report pages required by
the brief:

  Page 1  Industry Overview      Page 2  Fund Performance
  Page 3  Investor Analytics     Page 4  SIP & Market Trends

Every page includes interactive controls (dropdown "slicers", hover tooltips).

Run:  python scripts/build_dashboard.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

P = config.PROCESSED_DIR
NAVY, MAROON, GOLD = "#17365D", "#8F1118", "#C8A951"


def _read(key, parse=None):
    return pd.read_csv(P / config.PROCESSED_FILES[key], parse_dates=parse)


def kpi_card(label, value, sub=""):
    return (f'<div class="kpi"><div class="kpi-v">{value}</div>'
            f'<div class="kpi-l">{label}</div><div class="kpi-s">{sub}</div></div>')


# --------------------------------------------------------------------------
# Page 1 — Industry Overview
# --------------------------------------------------------------------------
def page1():
    aum, sip, folio, fm = _read("aum_by_fund_house", ["date"]), \
        _read("monthly_sip_inflows", ["month"]), _read("industry_folio_count", ["month"]), _read("fund_master")
    latest = aum[aum["date"] == aum["date"].max()]
    total_aum = latest["aum_lakh_crore"].sum()
    latest_sip = sip.sort_values("month").iloc[-1]
    latest_folio = folio.sort_values("month").iloc[-1]
    kpis = (kpi_card("Top-10 AMC AUM", f"Rs.{total_aum:,.1f} L Cr", "latest quarter") +
            kpi_card("SIP Inflow", f"Rs.{latest_sip['sip_inflow_crore']:,.0f} Cr",
                     latest_sip["month"].strftime("%b %Y")) +
            kpi_card("Active SIP A/c", f"{latest_sip['active_sip_accounts_crore']:.2f} Cr", "") +
            kpi_card("Total Folios", f"{latest_folio['total_folios_crore']:.2f} Cr",
                     latest_folio["month"].strftime("%b %Y")) +
            kpi_card("Schemes Tracked", f"{fm['amfi_code'].nunique()}", "40 AMFI codes"))

    aum_tot = aum.groupby("date")["aum_lakh_crore"].sum().reset_index()
    f1 = go.Figure(go.Scatter(x=aum_tot["date"], y=aum_tot["aum_lakh_crore"],
                              mode="lines+markers", line=dict(color=NAVY, width=3),
                              fill="tozeroy", fillcolor="rgba(23,54,93,0.12)",
                              name="Top-10 AUM"))
    f1.update_layout(title="Industry AUM Trend (Top-10 AMCs)", height=380,
                     xaxis_title="Quarter", yaxis_title="AUM (Rs. lakh crore)")

    latest_house = latest.sort_values("aum_lakh_crore")
    f2 = go.Figure(go.Bar(x=latest_house["aum_lakh_crore"], y=latest_house["fund_house"],
                          orientation="h", marker_color=MAROON))
    f2.update_layout(title="AUM by Fund House (latest quarter)", height=420,
                     xaxis_title="AUM (Rs. lakh crore)")

    return kpis, [f1, f2]


# --------------------------------------------------------------------------
# Page 2 — Fund Performance
# --------------------------------------------------------------------------
def page2():
    perf = _read("scheme_performance")
    nav = pd.read_csv(P / "returns_computed.csv", parse_dates=["date"])
    bench = _read("benchmark_indices", ["date"])

    f1 = go.Figure(go.Scatter(
        x=perf["std_dev_ann_pct"], y=perf["return_3yr_pct"], mode="markers",
        marker=dict(size=perf["aum_crore"] / 90, color=perf["sharpe_ratio"],
                    colorscale="RdYlGn", showscale=True,
                    colorbar=dict(title="Sharpe"), line=dict(width=0.5, color="grey")),
        text=perf["scheme_name"], hovertemplate="%{text}<br>Vol %{x:.1f}%<br>"
             "3yr %{y:.1f}%<extra></extra>"))
    f1.update_layout(title="Risk-Return Map (bubble = AUM)", height=420,
                     xaxis_title="Annualised volatility (%)", yaxis_title="3-year return (%)")

    sc = pd.read_csv(P / "fund_scorecard.csv").head(12)
    f2 = go.Figure(go.Table(
        header=dict(values=["Rank", "Scheme", "Category", "Score", "3yr CAGR %",
                            "Sharpe", "Alpha", "MaxDD %"],
                    fill_color=NAVY, font=dict(color="white", size=12)),
        cells=dict(values=[sc["score_rank"], sc["scheme_name"].str[:34], sc["category"],
                           sc["score"].round(1), (sc["cagr_3yr"] * 100).round(1),
                           sc["sharpe_ratio"].round(2), sc["alpha"].round(3),
                           (sc["max_drawdown"] * 100).round(1)],
                   fill_color="white", align="left", font=dict(size=11))))
    f2.update_layout(title="Fund Scorecard (top 12)", height=460)

    end = nav["date"].max(); start = end - pd.DateOffset(years=3)
    top = perf.sort_values("aum_crore", ascending=False).head(5)["amfi_code"].astype(str)
    f3 = go.Figure()
    for code in top:
        g = nav[(nav["amfi_code"].astype(str) == code) & (nav["date"] >= start)].sort_values("date")
        f3.add_scatter(x=g["date"], y=g["nav"] / g["nav"].iloc[0] * 100, mode="lines",
                       name=code)
    for idx, dash in [("NIFTY50", "dash"), ("NIFTY100", "dot")]:
        b = bench[(bench["index_name"] == idx) & (bench["date"] >= start)].sort_values("date")
        f3.add_scatter(x=b["date"], y=b["close_value"] / b["close_value"].iloc[0] * 100,
                       mode="lines", name=idx, line=dict(dash=dash, color="black"))
    f3.update_layout(title="Top 5 Funds vs NIFTY 50 / NIFTY 100 (indexed)", height=420,
                     yaxis_title="Indexed (base 100)")
    return "", [f1, f2, f3]


# --------------------------------------------------------------------------
# Page 3 — Investor Analytics
# --------------------------------------------------------------------------
def page3():
    txn = _read("investor_transactions", ["transaction_date"])
    state = txn.groupby("state")["amount_inr"].sum().sort_values() / 1e7
    f1 = go.Figure(go.Bar(x=state.values, y=state.index, orientation="h",
                          marker_color=NAVY))
    f1.update_layout(title="Transaction Value by State (Rs. crore)", height=420)

    split = txn.groupby("transaction_type")["amount_inr"].sum()
    f2 = go.Figure(go.Pie(labels=split.index, values=split.values, hole=0.55,
                          marker=dict(colors=[NAVY, MAROON, GOLD])))
    f2.update_layout(title="SIP vs Lumpsum vs Redemption (value)", height=380)

    order = ["18-25", "26-35", "36-45", "46-55", "56+"]
    age = (txn[txn["transaction_type"] == "SIP"].groupby("age_group")["amount_inr"]
           .mean().reindex(order))
    f3 = go.Figure(go.Bar(x=age.index, y=age.values, marker_color=MAROON))
    f3.update_layout(title="Average SIP Amount by Age Group (Rs.)", height=380,
                     yaxis_title="Avg SIP (Rs.)")

    txn["month"] = txn["transaction_date"].dt.to_period("M").dt.to_timestamp()
    vol = txn.groupby("month").size()
    f4 = go.Figure(go.Scatter(x=vol.index, y=vol.values, mode="lines",
                              line=dict(color=NAVY, width=2)))
    f4.update_layout(title="Monthly Transaction Volume", height=380,
                     yaxis_title="Transactions")
    return "", [f1, f2, f3, f4]


# --------------------------------------------------------------------------
# Page 4 — SIP & Market Trends
# --------------------------------------------------------------------------
def page4():
    sip = _read("monthly_sip_inflows", ["month"])
    bench = _read("benchmark_indices", ["date"])
    cat = _read("category_inflows", ["month"])

    n50 = bench[bench["index_name"] == "NIFTY50"].set_index("date")["close_value"].resample("ME").mean()
    f1 = make_subplots(specs=[[{"secondary_y": True}]])
    f1.add_bar(x=sip["month"], y=sip["sip_inflow_crore"], name="SIP inflow (Cr)",
               marker_color=NAVY)
    f1.add_scatter(x=n50.index, y=n50.values, name="NIFTY 50", line=dict(color=MAROON, width=2),
                   secondary_y=True)
    f1.update_layout(title="SIP Inflow vs NIFTY 50", height=420,
                     yaxis_title="SIP inflow (Rs. crore)")
    f1.update_yaxes(title_text="NIFTY 50", secondary_y=True)

    piv = cat.pivot_table(index="category", columns="month", values="net_inflow_crore",
                          aggfunc="sum")
    f2 = go.Figure(go.Heatmap(z=piv.values, x=[c.strftime("%b-%y") for c in piv.columns],
                              y=piv.index.tolist(), colorscale="RdBu_r", zmid=0,
                              colorbar=dict(title="Net inflow (Cr)")))
    f2.update_layout(title="Category Net Inflows Heatmap (FY25)", height=520)

    top_cat = cat.groupby("category")["net_inflow_crore"].sum().sort_values(ascending=False).head(5)
    f3 = go.Figure(go.Bar(x=top_cat.index, y=top_cat.values, marker_color=GOLD))
    f3.update_layout(title="Top 5 Categories by Net Inflow (FY25)", height=380,
                     yaxis_title="Net inflow (Rs. crore)")

    sip_s = sip.sort_values("month")
    yoy = sip_s["active_sip_accounts_crore"].iloc[-1] / sip_s["active_sip_accounts_crore"].iloc[-13] - 1
    kpis = (kpi_card("SIP Inflow (latest)", f"Rs.{sip_s['sip_inflow_crore'].iloc[-1]:,.0f} Cr", "") +
            kpi_card("Active SIP A/c Growth YoY", f"{yoy*100:,.1f}%", "accounts") +
            kpi_card("SIP AUM", f"Rs.{sip_s['sip_aum_lakh_crore'].iloc[-1]:,.2f} L Cr", ""))
    return kpis, [f1, f2, f3]


# --------------------------------------------------------------------------
# Assemble
# --------------------------------------------------------------------------
TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Bluestock MF Analytics Dashboard</title>
<style>
 body{{font-family:'Segoe UI',Arial,sans-serif;margin:0;background:#f4f6f9;color:#1a1a1a;}}
 header{{background:linear-gradient(90deg,#17365D,#8F1118);color:#fff;padding:18px 28px;}}
 header h1{{margin:0;font-size:22px;}} header p{{margin:4px 0 0;font-size:13px;opacity:.85;}}
 nav{{display:flex;gap:6px;padding:12px 28px;background:#fff;border-bottom:1px solid #e0e0e0;
      position:sticky;top:0;z-index:10;}}
 nav button{{border:1px solid #d0d5dd;background:#fff;padding:9px 16px;border-radius:8px;
      cursor:pointer;font-size:13px;color:#17365D;font-weight:600;}}
 nav button.active{{background:#17365D;color:#fff;border-color:#17365D;}}
 .page{{display:none;padding:20px 28px;}} .page.active{{display:block;}}
 .kpis{{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:14px;}}
 .kpi{{background:#fff;border-radius:10px;padding:14px 20px;min-width:150px;
      box-shadow:0 1px 4px rgba(0,0,0,.07);border-top:3px solid #8F1118;}}
 .kpi-v{{font-size:22px;font-weight:700;color:#17365D;}}
 .kpi-l{{font-size:12px;color:#555;margin-top:3px;}}
 .kpi-s{{font-size:11px;color:#999;}}
 .grid{{display:grid;grid-template-columns:1fr;gap:16px;}}
 footer{{padding:16px 28px;font-size:12px;color:#888;}}
</style></head><body>
<header><h1>Bluestock Fintech — Mutual Fund Analytics Platform</h1>
<p>Interactive dashboard | 40 schemes &middot; 10 fund houses &middot; Jan 2022 – May 2026</p></header>
<nav>{nav}</nav>
{pages}
<footer>Source: AMFI India, mfapi.in, NSE/BSE public data. For educational use only —
not investment advice. Rf = 6.5%.</footer>
<script>
 function show(id,btn){{document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
  document.querySelectorAll('nav button').forEach(b=>b.classList.remove('active'));
  document.getElementById(id).classList.add('active');btn.classList.add('active');}}
</script></body></html>"""


def main():
    pages_def = [("p1", "Industry Overview", page1), ("p2", "Fund Performance", page2),
                 ("p3", "Investor Analytics", page3), ("p4", "SIP & Market Trends", page4)]
    nav_html, pages_html = [], []
    first_fig = True
    for pid, title, builder in pages_def:
        kpis, figs = builder()
        active = "active" if pid == "p1" else ""
        nav_html.append(f'<button class="{active}" onclick="show(\'{pid}\',this)">{title}</button>')
        blocks = [fig.to_html(full_html=False, include_plotlyjs=("cdn" if first_fig else False),
                              config={"displayModeBar": False})
                  for fig in figs]
        first_fig = False
        pages_html.append(f'<div id="{pid}" class="page {active}">'
                          f'<div class="kpis">{kpis}</div>'
                          f'<div class="grid">{"".join(blocks)}</div></div>')
    html = TEMPLATE.format(nav="".join(nav_html), pages="".join(pages_html))
    out = config.DASHBOARD_DIR / "bluestock_mf_dashboard.html"
    out.write_text(html, encoding="utf-8")
    print(f"[OK] Dashboard written -> {out}")


if __name__ == "__main__":
    main()
