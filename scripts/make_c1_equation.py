"""Render the C1 spline expansion as a transparent vector SVG."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    mpl.rcParams.update(
        {
            "mathtext.fontset": "cm",
            "svg.fonttype": "path",
            "figure.facecolor": "none",
            "savefig.facecolor": "none",
        }
    )
    fig = plt.figure(figsize=(7.2, 1.35))
    fig.text(
        0.5,
        0.5,
        r"$\sum_{m=1}^{K_j} B_m(f_k)\,w_{j,m}^{(\delta)}$",
        color="white",
        fontsize=35,
        ha="center",
        va="center",
    )
    fig.savefig(
        ROOT / "C1_pspline_equation.svg",
        transparent=True,
        bbox_inches="tight",
        pad_inches=0.03,
    )
    plt.close(fig)


if __name__ == "__main__":
    main()
