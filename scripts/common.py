"""Shared slide-scale styling and export helpers."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "_build"
BUILD.mkdir(parents=True, exist_ok=True)

INK = "#20252B"
MID = "#66707A"
GRID = "#D9DEE3"
LIGHT = "#EEF1F4"
ORANGE = "#F28E2B"
BLUE = "#4E79A7"
PURPLE = "#6F4E9C"
WHITE = "#FFFFFF"


def set_talk_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 15,
            "axes.labelsize": 17,
            "xtick.labelsize": 14,
            "ytick.labelsize": 14,
            "legend.fontsize": 13,
            "axes.edgecolor": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "text.color": INK,
            "axes.linewidth": 1.0,
            "lines.linewidth": 2.2,
            "savefig.facecolor": WHITE,
            "figure.facecolor": WHITE,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def quiet_axes(ax: plt.Axes, *, grid: bool = True) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    if grid:
        ax.grid(True, color=GRID, linewidth=0.8, alpha=0.8)
        ax.set_axisbelow(True)


def export_static(fig: plt.Figure, stem: str) -> None:
    """Export vector PDF at final size and a 300-dpi PNG."""
    fig.savefig(ROOT / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.08)
    fig.savefig(ROOT / f"{stem}.png", dpi=300, bbox_inches="tight", pad_inches=0.08)

