"""
recommender.py — Day 6: Simple rule-based fund recommender.

Input : investor risk appetite (Low / Moderate / High)
Output: top-3 funds by Sharpe ratio whose risk grade matches the appetite.

Mapping of appetite -> SEBI risk grades
    Low      -> {Low}
    Moderate -> {Moderate, Moderately High}
    High     -> {High, Very High}

Usage:
    python scripts/recommender.py            # prints recommendations for all 3 appetites
    from recommender import recommend        # programmatic use
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

APPETITE_MAP = {
    "Low": {"Low"},
    "Moderate": {"Moderate", "Moderately High"},
    "High": {"High", "Very High"},
}


def recommend(appetite: str, perf: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """Return the top-N funds by Sharpe within the matching risk grade(s)."""
    if appetite not in APPETITE_MAP:
        raise ValueError(f"appetite must be one of {list(APPETITE_MAP)}")
    grades = APPETITE_MAP[appetite]
    pool = perf[perf["risk_grade"].isin(grades)].copy()
    pool = pool.sort_values("sharpe_ratio", ascending=False).head(top_n)
    cols = ["amfi_code", "scheme_name", "category", "risk_grade",
            "return_3yr_pct", "sharpe_ratio", "sortino_ratio", "expense_ratio_pct"]
    return pool[cols].reset_index(drop=True)


def main() -> None:
    perf = pd.read_csv(config.PROCESSED_DIR / config.PROCESSED_FILES["scheme_performance"])
    for appetite in ["Low", "Moderate", "High"]:
        print("=" * 78)
        print(f"RECOMMENDATIONS — risk appetite: {appetite}")
        print("=" * 78)
        rec = recommend(appetite, perf)
        print(rec.to_string(index=False))
        print()


if __name__ == "__main__":
    main()
