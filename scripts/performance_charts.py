"""
performance_charts.py — Day 4 visuals.

  * Benchmark comparison: top-5 funds vs NIFTY 50 / NIFTY 100 (3 years)
  * Risk-return bubble chart (return vs volatility, bubble = AUM)
  * Fund scorecard — top 15
  * Drawdown profile of the largest fund

Run:  python scripts/performance_charts.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
from charts import MAROON, NAVY, PALETTE, save  # noqa: E402

P = config.PROCESSED_DIR


def chart_benchmark(nav, bench, perf, fm):
    top = perf.sort_values("aum_crore", ascending=False).head(5)
    end = nav["date"].max()
    start = end - pd.DateOffset(years=3)
    nav3 = nav[nav["date"] >= start]

    fig, ax = plt.subplots(figsize=(11, 6))
    for i, code in enumerate(top["amfi_code"].astype(str)):
        g = nav3[nav3["amfi_code"].astype(str) == code].sort_values("date")
        if g.empty:
            continue
        name = fm.loc[fm["amfi_code"].astype(str) == code, "scheme_name"].iloc[0][:30]
        ax.plot(g["date"], g["nav"] / g["nav"].iloc[0] * 100, lw=1.4,
                color=PALETTE[i], label=name)

    for idx_name, style in [("NIFTY50", "--"), ("NIFTY100", ":")]:
        b = bench[(bench["index_name"] == idx_name) & (bench["date"] >= start)].sort_values("date")
        ax.plot(b["date"], b["close_value"] / b["close_value"].iloc[0] * 100,
                lw=2.0, linestyle=style, color="#222222", label=idx_name)
    ax.set_title("Top 5 Funds vs NIFTY 50 & NIFTY 100 (3-year, indexed to 100)")
    ax.set_xlabel("Date"); ax.set_ylabel("Indexed value (base = 100)")
    ax.legend(fontsize=7.5, ncol=2)
    save(fig, "21_benchmark_comparison")


def chart_risk_return(perf):
    fig, ax = plt.subplots(figsize=(10, 6.5))
    sc = ax.scatter(perf["std_dev_ann_pct"], perf["return_3yr_pct"],
                    s=perf["aum_crore"] / 90, alpha=0.6,
                    c=perf["sharpe_ratio"], cmap="RdYlGn", edgecolor="grey")
    plt.colorbar(sc, ax=ax, label="Sharpe ratio")
    for _, r in perf.iterrows():
        if r["aum_crore"] > 8000 or r["sharpe_ratio"] > 1.3:
            ax.annotate(r["scheme_name"][:18], (r["std_dev_ann_pct"], r["return_3yr_pct"]),
                        fontsize=6, alpha=0.8)
    ax.set_title("Risk-Return Map (bubble size = AUM, colour = Sharpe)")
    ax.set_xlabel("Annualised volatility / Std Dev (%)")
    ax.set_ylabel("3-year return (%)")
    save(fig, "22_risk_return_bubble")


def chart_scorecard(scorecard):
    top = scorecard.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 7))
    colors = [MAROON if s >= 70 else NAVY for s in top["score"]]
    ax.barh(top["scheme_name"].str[:34], top["score"], color=colors)
    ax.set_title("Fund Scorecard — Top 15 (composite 0-100)")
    ax.set_xlabel("Composite score")
    ax.axvline(70, color="grey", ls="--", lw=1)
    save(fig, "23_fund_scorecard_top15")


def chart_drawdown(nav, fm):
    code = str(nav.groupby("amfi_code")["nav"].count().idxmax())
    g = nav[nav["amfi_code"].astype(str) == code].sort_values("date")
    dd = (g["nav"] / g["nav"].cummax() - 1) * 100
    name = fm.loc[fm["amfi_code"].astype(str) == code, "scheme_name"].iloc[0]
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.fill_between(g["date"], dd, color=MAROON, alpha=0.5)
    ax.plot(g["date"], dd, color=MAROON, lw=0.9)
    ax.set_title(f"Drawdown Profile — {name[:40]}")
    ax.set_xlabel("Date"); ax.set_ylabel("Drawdown (%)")
    save(fig, "24_drawdown_profile")


def main():
    nav = pd.read_csv(P / "returns_computed.csv", parse_dates=["date"])
    bench = pd.read_csv(P / config.PROCESSED_FILES["benchmark_indices"], parse_dates=["date"])
    perf = pd.read_csv(P / config.PROCESSED_FILES["scheme_performance"])
    fm = pd.read_csv(P / config.PROCESSED_FILES["fund_master"])
    scorecard = pd.read_csv(P / "fund_scorecard.csv")

    print("Generating performance charts ...")
    chart_benchmark(nav, bench, perf, fm)
    chart_risk_return(perf)
    chart_scorecard(scorecard)
    chart_drawdown(nav, fm)
    print(f"[OK] performance charts -> {config.CHARTS_DIR}")


if __name__ == "__main__":
    main()
