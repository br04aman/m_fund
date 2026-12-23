"""
charts.py — Shared Matplotlib/Seaborn styling and save helper.

Keeps every chart in the project visually consistent (Bluestock brand palette:
maroon #8F1118, navy #17365D) and writes publication-quality PNGs to
reports/charts/.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless rendering
import matplotlib.pyplot as plt  # noqa: E402
import seaborn as sns  # noqa: E402

from config import CHARTS_DIR  # noqa: E402


MAROON = "#8F1118"
NAVY = "#17365D"
PALETTE = [NAVY, MAROON, "#2E86AB", "#C8A951", "#4C9F70", "#6A4C93",
           "#E07A5F", "#3D405B", "#81B29A", "#B56576"]


def setup_style() -> None:
    """Apply the project-wide chart theme."""
    sns.set_theme(style="whitegrid", palette=PALETTE)
    plt.rcParams.update({
        "figure.dpi": 120,
        "savefig.dpi": 150,
        "font.size": 10.5,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "axes.edgecolor": "#cccccc",
        "axes.titlecolor": NAVY,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def save(fig, name: str) -> Path:
    """Save a figure to reports/charts/<name>.png and close it."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    out = CHARTS_DIR / f"{name}.png"
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


setup_style()
