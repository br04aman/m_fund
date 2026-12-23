"""
live_nav_fetch.py — Day 1: Fetch live/historical NAV from mfapi.in.

Calls the public mfapi.in REST API (no authentication required) for five
selected schemes plus the HDFC Top 100 anchor scheme, and stores each JSON
NAV series as a CSV in data/raw/.

The API is best-effort: if the machine has no internet access the script logs
the failure and continues so the offline pipeline is never broken.

Run:  python scripts/live_nav_fetch.py
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from time import sleep

import pandas as pd
import requests

import config

API_TEMPLATE = "https://api.mfapi.in/mf/{code}"

# scheme_code -> label.  Codes are the real mfapi.in codes cited in the brief.
SCHEMES = {
    125497: "HDFC Top 100 (anchor)",
    119551: "SBI Bluechip",
    120503: "ICICI Prudential Bluechip",
    118632: "Nippon India Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip",
}

TIMEOUT = 15  # seconds


def fetch_scheme(code: int, label: str) -> pd.DataFrame | None:
    """Fetch one scheme's NAV history and return a tidy DataFrame (or None)."""
    url = API_TEMPLATE.format(code=code)
    try:
        resp = requests.get(url, timeout=TIMEOUT)
        resp.raise_for_status()
        payload = json.loads(resp.text)
    except Exception as exc:  # network / parse failures are non-fatal
        print(f"  [!] {label} ({code}) fetch failed: {exc}")
        return None

    records = payload.get("data", [])
    if not records:
        print(f"  [!] {label} ({code}) returned no data rows")
        return None

    df = pd.DataFrame(records)
    df["scheme_code"] = code
    df["scheme_name"] = label
    df["fetched_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return df


def main() -> None:
    config.ensure_dirs()
    print("Fetching live NAV data from mfapi.in ...")
    saved = 0
    for code, label in SCHEMES.items():
        df = fetch_scheme(code, label)
        if df is None:
            continue
        out = config.RAW_DIR / f"live_nav_{code}.csv"
        df.to_csv(out, index=False)
        print(f"  [OK] {label:32s} -> {out.name}  ({len(df)} rows)")
        saved += 1
        sleep(0.5)  # be polite to the public API

    if saved == 0:
        print("  [!] No live data fetched (offline environment). "
              "Pipeline continues using bundled datasets.")
    else:
        print(f"  [OK] {saved} live NAV file(s) saved to data/raw/")


if __name__ == "__main__":
    main()
