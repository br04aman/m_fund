"""
compute_metrics.py — Day 4: Fund Performance & Risk Analytics.

Computes, from the daily NAV history, per-scheme:
  * daily returns            * annualised (CAGR) 1yr / 3yr / 5yr
  * Sharpe ratio (Rf = 6.5%) * Sortino ratio
  * Alpha & Beta vs NIFTY 100 (OLS via scipy.stats.linregress)
  * Maximum drawdown         * composite Fund Scorecard (0-100)

Outputs (data/processed/):
  returns_computed.csv, cagr_report.csv, sharpe_values.csv,
  sortino_values.csv, alpha_beta.csv, max_drawdown.csv,
  fund_scorecard.csv, benchmark_tracking_error.csv

Run:  python scripts/compute_metrics.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

RF = config.RISK_FREE_RATE
TD = config.TRADING_DAYS


def _load() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    nav = pd.read_csv(config.PROCESSED_DIR / config.PROCESSED_FILES["nav_history"],
                      parse_dates=["date"])
    fm = pd.read_csv(config.PROCESSED_DIR / config.PROCESSED_FILES["fund_master"])
    bench = pd.read_csv(config.PROCESSED_DIR / config.PROCESSED_FILES["benchmark_indices"],
                        parse_dates=["date"])
    return nav, fm, bench


def daily_returns(nav: pd.DataFrame) -> pd.DataFrame:
    """Daily % returns for each scheme (returns + annualised vol)."""
    nav = nav.sort_values(["amfi_code", "date"])
    nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()
    return nav


def cagr_table(nav: pd.DataFrame) -> pd.DataFrame:
    """Trailing 1/3/5-year CAGR per scheme using actual trading-day counts."""
    rows = []
    for code, grp in nav.groupby("amfi_code"):
        grp = grp.sort_values("date")
        end_date, end_nav = grp["date"].iloc[-1], grp["nav"].iloc[-1]
        rec = {"amfi_code": code}
        for label, years in [("1yr", 1), ("3yr", 3), ("5yr", 5)]:
            start_date = end_date - pd.DateOffset(years=years)
            window = grp[grp["date"] >= start_date]
            if len(window) < 2:
                rec[f"cagr_{label}"] = np.nan
                continue
            start_nav = window["nav"].iloc[0]
            n_days = len(window) - 1
            rec[f"cagr_{label}"] = (end_nav / start_nav) ** (TD / n_days) - 1
        rows.append(rec)
    return pd.DataFrame(rows)


def sharpe_sortino(nav: pd.DataFrame) -> pd.DataFrame:
    """Annualised Sharpe & Sortino ratios per scheme."""
    rows = []
    for code, grp in nav.groupby("amfi_code"):
        r = grp["daily_return"].dropna()
        if r.empty:
            continue
        ann_ret = r.mean() * TD
        ann_vol = r.std() * np.sqrt(TD)
        sharpe = (ann_ret - RF) / ann_vol if ann_vol else np.nan
        downside = r[r < 0].std() * np.sqrt(TD)
        sortino = (ann_ret - RF) / downside if downside else np.nan
        rows.append({"amfi_code": code, "ann_return": ann_ret,
                     "ann_vol": ann_vol, "sharpe_ratio": sharpe,
                     "sortino_ratio": sortino})
    return pd.DataFrame(rows)


def alpha_beta(nav: pd.DataFrame, bench: pd.DataFrame,
               index_name: str = "NIFTY100") -> pd.DataFrame:
    """OLS regression of fund daily returns on benchmark daily returns."""
    b = bench[bench["index_name"] == index_name].sort_values("date")
    b["bench_return"] = b["close_value"].pct_change()
    b = b[["date", "bench_return"]]
    rows = []
    for code, grp in nav.groupby("amfi_code"):
        merged = grp[["date", "daily_return"]].merge(b, on="date", how="inner").dropna()
        if len(merged) < 30:
            continue
        res = stats.linregress(merged["bench_return"], merged["daily_return"])
        rows.append({"amfi_code": code, "beta": res.slope,
                     "alpha": res.intercept * TD,
                     "r_squared": res.rvalue ** 2, "p_value": res.pvalue})
    return pd.DataFrame(rows)


def max_drawdown(nav: pd.DataFrame) -> pd.DataFrame:
    """Worst peak-to-trough decline per scheme and its date range."""
    rows = []
    for code, grp in nav.groupby("amfi_code"):
        grp = grp.sort_values("date")
        cummax = grp["nav"].cummax()
        dd = grp["nav"] / cummax - 1
        trough_idx = dd.idxmin()
        trough_date = grp.loc[trough_idx, "date"]
        peak_date = grp.loc[grp.loc[:trough_idx, "nav"].idxmax(), "date"]
        rows.append({"amfi_code": code, "max_drawdown": dd.min(),
                     "peak_date": peak_date, "trough_date": trough_date})
    return pd.DataFrame(rows)


def tracking_error(nav: pd.DataFrame, bench: pd.DataFrame,
                   index_name: str = "NIFTY100") -> pd.DataFrame:
    """Annualised tracking error = std(fund_return - benchmark_return)."""
    b = bench[bench["index_name"] == index_name].sort_values("date")
    b["bench_return"] = b["close_value"].pct_change()
    b = b[["date", "bench_return"]]
    rows = []
    for code, grp in nav.groupby("amfi_code"):
        merged = grp[["date", "daily_return"]].merge(b, on="date", how="inner").dropna()
        if merged.empty:
            continue
        te = (merged["daily_return"] - merged["bench_return"]).std() * np.sqrt(TD)
        rows.append({"amfi_code": code, "tracking_error_ann": te})
    return pd.DataFrame(rows)


def build_scorecard(perf, cagr, sharpe, alphabeta, mdd, fm) -> pd.DataFrame:
    """Composite 0-100 scorecard.

    Score = 30%*(3yr return rank) + 25%*(Sharpe rank) + 20%*(Alpha rank)
          + 15%*(Expense ratio rank, inverse) + 10%*(Max DD rank, inverse)
    """
    df = fm[["amfi_code", "scheme_name", "fund_house", "category", "plan",
             "expense_ratio_pct"]].copy()
    df = df.merge(cagr, on="amfi_code", how="left")
    df = df.merge(sharpe[["amfi_code", "sharpe_ratio"]], on="amfi_code", how="left")
    df = df.merge(alphabeta[["amfi_code", "alpha"]], on="amfi_code", how="left")
    df = df.merge(mdd[["amfi_code", "max_drawdown"]], on="amfi_code", how="left")

    n = len(df)
    # percentile ranks (0=worst .. 1=best)
    df["r_3yr"] = df["cagr_3yr"].rank(pct=True)
    df["r_sharpe"] = df["sharpe_ratio"].rank(pct=True)
    df["r_alpha"] = df["alpha"].rank(pct=True)
    df["r_expense"] = df["expense_ratio_pct"].rank(pct=True, ascending=False)  # lower = better
    df["r_mdd"] = df["max_drawdown"].rank(pct=True)                            # closer to 0 = better

    df["score"] = (0.30 * df["r_3yr"] + 0.25 * df["r_sharpe"] +
                   0.20 * df["r_alpha"] + 0.15 * df["r_expense"] +
                   0.10 * df["r_mdd"]) * 100
    df["score_rank"] = df["score"].rank(ascending=False).astype(int)
    return df.sort_values("score", ascending=False)


def main() -> None:
    nav, fm, bench = _load()
    nav = daily_returns(nav)

    cagr = cagr_table(nav)
    ss = sharpe_sortino(nav)
    ab = alpha_beta(nav, bench)
    mdd = max_drawdown(nav)
    te = tracking_error(nav, bench)
    scorecard = build_scorecard(None, cagr, ss, ab, mdd, fm)

    P = config.PROCESSED_DIR
    nav[["amfi_code", "date", "nav", "daily_return"]].to_csv(
        P / "returns_computed.csv", index=False)
    cagr.merge(fm[["amfi_code", "scheme_name"]], on="amfi_code").to_csv(
        P / "cagr_report.csv", index=False)
    ss.merge(fm[["amfi_code", "scheme_name"]], on="amfi_code").to_csv(
        P / "sharpe_values.csv", index=False)
    ss[["amfi_code", "sortino_ratio"]].merge(
        fm[["amfi_code", "scheme_name"]], on="amfi_code").to_csv(
        P / "sortino_values.csv", index=False)
    ab.merge(fm[["amfi_code", "scheme_name"]], on="amfi_code").to_csv(
        P / "alpha_beta.csv", index=False)
    mdd.merge(fm[["amfi_code", "scheme_name"]], on="amfi_code").to_csv(
        P / "max_drawdown.csv", index=False)
    te.merge(fm[["amfi_code", "scheme_name"]], on="amfi_code").to_csv(
        P / "benchmark_tracking_error.csv", index=False)
    scorecard.to_csv(P / "fund_scorecard.csv", index=False)

    print("Performance analytics complete.")
    print(f"  cagr_report.csv          {cagr.shape}")
    print(f"  alpha_beta.csv           {ab.shape}")
    print(f"  fund_scorecard.csv       {scorecard.shape}")
    print("\nTop 5 funds by composite scorecard:")
    print(scorecard[["scheme_name", "category", "score", "sharpe_ratio",
                     "alpha", "max_drawdown"]].head(5).to_string(index=False))


if __name__ == "__main__":
    main()
