"""
run_queries.py — Execute every statement in sql/queries.sql against the SQLite
database and write the result sets to reports/sql_query_results.txt.

Run:  python scripts/run_queries.py
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402


def main() -> None:
    sql_text = (config.SQL_DIR / "queries.sql").read_text(encoding="utf-8")
    # Split on ';' at end of statement, drop comments-only fragments.
    statements = []
    buf = []
    for line in sql_text.splitlines():
        if line.strip().startswith("--") or not line.strip():
            continue
        buf.append(line)
        if line.rstrip().endswith(";"):
            statements.append(" ".join(buf).rstrip(";").strip())
            buf = []

    con = sqlite3.connect(config.DB_PATH)
    out_lines = []
    for i, stmt in enumerate(statements, start=1):
        df = pd.read_sql_query(stmt, con)
        header = f"\n{'='*78}\nQ{i}: {' '.join(stmt.split())[:110]}...\n{'='*78}"
        print(header)
        body = df.to_string(index=False)
        print(body)
        out_lines.append(header + "\n" + body)

    con.close()
    (config.REPORTS_DIR / "sql_query_results.txt").write_text(
        "\n".join(out_lines), encoding="utf-8")
    print(f"\n[OK] {len(statements)} queries executed -> "
          f"{config.REPORTS_DIR / 'sql_query_results.txt'}")


if __name__ == "__main__":
    main()
