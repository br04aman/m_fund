"""
run_pipeline.py — Bluestock Fintech Mutual Fund Analytics Platform
==================================================================
Master orchestration script. Runs every stage of the pipeline in order so the
whole platform can be rebuilt end-to-end with a single command:

    python run_pipeline.py

Stages
------
  Day 1  ingest      data_ingestion.py        stage raw files + quality report
  Day 1  live        live_nav_fetch.py        fetch live NAVs (mfapi.in)
  Day 2  clean       clean_data.py            clean -> data/processed/
  Day 2  db          load_database.py         build SQLite star schema
  Day 2  sql         run_queries.py           run the 10 analytical queries
  nb     notebooks   make_notebooks.py        generate the 5 notebooks
  Day 3  eda         eda_analysis.py          20 EDA charts + findings
  Day 4  metrics     compute_metrics.py       CAGR / Sharpe / Alpha / scorecard
  Day 4  perfcharts  performance_charts.py    benchmark & risk charts
  Day 6  advanced    advanced_analytics.py    VaR / CVaR / HHI / SIP continuity
  Day 5  dashboard   build_dashboard.py       interactive HTML dashboard
  Day 7  capture     capture_dashboard.py     dashboard screenshots (Chrome)
  Day 7  report      build_report.py          Final_Report.pdf
  Day 7  deck        build_presentation.py    12-slide PPTX

Optional flags
--------------
    python run_pipeline.py --skip-live        skip the live mfapi.in fetch
    python run_pipeline.py --skip-capture     skip headless-browser screenshots
    python run_pipeline.py --only metrics     run a single named stage
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"

# (stage key, human label, script filename, optional)
STAGES = [
    ("ingest",     "Day 1 · Data ingestion (ETL)",        "data_ingestion.py",       False),
    ("live",       "Day 1 · Live NAV fetch (mfapi.in)",   "live_nav_fetch.py",       True),
    ("clean",      "Day 2 · Data cleaning",               "clean_data.py",           False),
    ("db",         "Day 2 · SQLite star schema",          "load_database.py",        False),
    ("sql",        "Day 2 · Analytical SQL queries",      "run_queries.py",          False),
    ("notebooks",  "—     · Generate notebooks",          "make_notebooks.py",       True),
    ("eda",        "Day 3 · Exploratory data analysis",   "eda_analysis.py",         False),
    ("metrics",    "Day 4 · Performance metrics",         "compute_metrics.py",      False),
    ("perfcharts", "Day 4 · Performance charts",          "performance_charts.py",   False),
    ("advanced",   "Day 6 · Advanced risk analytics",     "advanced_analytics.py",   False),
    ("dashboard",  "Day 5 · Interactive dashboard",       "build_dashboard.py",      False),
    ("capture",    "Day 7 · Dashboard screenshots",       "capture_dashboard.py",    True),
    ("report",     "Day 7 · Final report PDF",            "build_report.py",         False),
    ("deck",       "Day 7 · Presentation deck",           "build_presentation.py",   False),
]


def run_stage(label: str, script: str) -> bool:
    path = SCRIPTS / script
    print("\n" + "=" * 78)
    print(f"  {label}")
    print(f"  -> python scripts/{script}")
    print("=" * 78, flush=True)
    t0 = time.time()
    proc = subprocess.run([sys.executable, str(path)], cwd=str(ROOT))
    dt = time.time() - t0
    status = "OK" if proc.returncode == 0 else f"FAILED (exit {proc.returncode})"
    print(f"  [{status}]  {script}  ({dt:0.1f}s)", flush=True)
    return proc.returncode == 0


def main() -> None:
    ap = argparse.ArgumentParser(description="Bluestock MF analytics pipeline")
    ap.add_argument("--skip-live", action="store_true",
                    help="skip the live NAV fetch (network)")
    ap.add_argument("--skip-capture", action="store_true",
                    help="skip headless-browser dashboard screenshots")
    ap.add_argument("--only", metavar="STAGE",
                    help="run a single stage by key (e.g. metrics)")
    args = ap.parse_args()

    stages = STAGES
    if args.only:
        stages = [s for s in STAGES if s[0] == args.only]
        if not stages:
            keys = ", ".join(s[0] for s in STAGES)
            raise SystemExit(f"Unknown stage '{args.only}'. Valid keys: {keys}")

    print("Bluestock Fintech — Mutual Fund Analytics Platform")
    print(f"Root: {ROOT}")
    t0 = time.time()
    failures: list[str] = []

    for key, label, script, optional in stages:
        if key == "live" and args.skip_live:
            print(f"\n[skip] {label} (--skip-live)")
            continue
        if key == "capture" and args.skip_capture:
            print(f"\n[skip] {label} (--skip-capture)")
            continue
        ok = run_stage(label, script)
        if not ok:
            if optional:
                print(f"  [warn] optional stage '{key}' failed — continuing.")
            else:
                failures.append(key)

    print("\n" + "=" * 78)
    if failures:
        print(f"PIPELINE FINISHED WITH FAILURES: {', '.join(failures)}")
        sys.exit(1)
    print(f"PIPELINE COMPLETE  ({time.time() - t0:0.1f}s)")
    print("Deliverables: dashboard/bluestock_mf_dashboard.html, "
          "reports/Final_Report.pdf, reports/Bluestock_MF_Presentation.pptx")
    print("=" * 78)


if __name__ == "__main__":
    main()
