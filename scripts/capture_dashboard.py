"""
capture_dashboard.py — render dashboard/bluestock_mf_dashboard.html to PNG
screenshots (one per page) using headless Chrome/Edge.

The dashboard is a single HTML file whose four pages are toggled by a small
JS ``show()`` function.  To screenshot each page we write a temporary copy of
the HTML with an extra ``load`` listener that activates the target page, then
invoke the browser in headless mode.

Outputs -> reports/charts/dashboard_p1.png .. dashboard_p4.png
Run:      python scripts/capture_dashboard.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
PAGES = [("p1", "dashboard_p1"), ("p2", "dashboard_p2"),
         ("p3", "dashboard_p3"), ("p4", "dashboard_p4")]

# Activate the requested page once the document + plotly have loaded.
ACTIVATE = """
<script>
window.addEventListener('load', function () {{
  setTimeout(function () {{
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.getElementById('{pid}').classList.add('active');
  }}, 400);
}});
</script>
"""


def find_browser() -> str:
    for b in BROWSERS:
        if Path(b).exists():
            return b
    raise FileNotFoundError("No Chrome/Edge browser found for headless capture.")


def capture() -> None:
    browser = find_browser()
    src = (config.DASHBOARD_DIR / "bluestock_mf_dashboard.html").read_text(encoding="utf-8")
    config.CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        profile = tmp / "chrome-profile"
        for pid, out_name in PAGES:
            html = src.replace("</body>", ACTIVATE.format(pid=pid) + "</body>")
            f = tmp / f"{out_name}.html"
            f.write_text(html, encoding="utf-8")
            png = config.CHARTS_DIR / f"{out_name}.png"
            cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                   "--no-sandbox", "--no-first-run", "--disable-extensions",
                   f"--user-data-dir={profile}",
                   "--force-device-scale-factor=1",
                   "--virtual-time-budget=9000",
                   "--window-size=1400,2100",
                   f"--screenshot={png}", f.as_uri()]
            # Redirect to DEVNULL: Chrome spawns helper processes that inherit
            # the stdout/stderr handles, which would deadlock a piped capture.
            subprocess.run(cmd, check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            ok = png.exists() and png.stat().st_size > 0
            print(f"[{'OK' if ok else 'FAIL'}] {out_name}.png -> {png}", flush=True)


if __name__ == "__main__":
    capture()
