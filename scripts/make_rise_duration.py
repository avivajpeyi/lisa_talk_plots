"""Plot RISE against observation duration for the three LISA models."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, LogLocator

from common import BLUE, GRID, ORANGE, PURPLE, export_static, set_talk_style


RED = "#C62828"
DURATIONS_MONTHS = np.array([1.0, 6.0, 12.0])
MODELS = {
    r"$\mathcal{H}_0$": {"color": ORANGE, "marker": "o", "linestyle": "-"},
    r"$\mathcal{H}_1$": {"color": BLUE, "marker": "s", "linestyle": "--"},
    r"$\mathcal{H}_2$": {"color": PURPLE, "marker": "^", "linestyle": ":"},
}

# RISE values transcribed from Table lisa_results.  They are converted to
# percentages only for display; no transformation is applied to the metric.
RISE = {
    "noise4a": {
        r"$\mathcal{H}_0$": np.array([4.3e-3, 4.7e-3, 4.4e-3]),
        r"$\mathcal{H}_1$": np.array([4.5e-3, 4.7e-3, 4.4e-3]),
        r"$\mathcal{H}_2$": np.array([4.7e-3, 5.3e-3, 5.0e-3]),
    },
    "noise5a": {
        r"$\mathcal{H}_0$": np.array([3.3e-2, 3.3e-2, 3.3e-2]),
        r"$\mathcal{H}_1$": np.array([2.2e-2, 1.8e-2, 2.2e-2]),
        r"$\mathcal{H}_2$": np.array([1.1e-3, 9.8e-4, 8.6e-4]),
    },
}


def _percent_label(value: float, _position: int) -> str:
    return f"{value:g}%"


def make_plot(noise: str, stem: str) -> None:
    fig, ax = plt.subplots(figsize=(7.6, 4.7), constrained_layout=True)

    for model, style in MODELS.items():
        values_percent = 100.0 * RISE[noise][model]
        ax.plot(
            DURATIONS_MONTHS,
            values_percent,
            label=model,
            color=style["color"],
            marker=style["marker"],
            linestyle=style["linestyle"],
            markersize=8.5,
            markeredgecolor="white",
            markeredgewidth=1.1,
            linewidth=2.8,
        )

    if noise == "noise5a":
        h0_at_one_month = 100.0 * RISE[noise][r"$\mathcal{H}_0$"][0]
        h2_at_one_month = 100.0 * RISE[noise][r"$\mathcal{H}_2$"][0]
        ax.annotate(
            "",
            xy=(1.45, h0_at_one_month),
            xytext=(1.45, h2_at_one_month),
            arrowprops={"arrowstyle": "<->", "color": RED, "linewidth": 2.0},
        )
        ax.text(
            1.62,
            np.sqrt(h0_at_one_month * h2_at_one_month),
            r"$30\times$ lower",
            color=RED,
            fontsize=17,
            fontweight="bold",
            ha="left",
            va="center",
        )

    ax.set_yscale("log")
    ax.set_xlim(0.4, 12.6)
    ax.set_ylim(0.07, 8.0)
    ax.set_xticks(DURATIONS_MONTHS, ["1 month", "6 months", "1 year"])
    ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
    ax.yaxis.set_major_formatter(FuncFormatter(_percent_label))
    ax.yaxis.set_minor_formatter(FuncFormatter(lambda _v, _p: ""))
    ax.set_xlabel("Observation duration", fontsize=23, labelpad=10)
    ax.set_ylabel("Relative error", fontsize=23, labelpad=10)
    ax.tick_params(axis="both", which="major", labelsize=19, length=7, width=1.3)
    ax.tick_params(axis="y", which="minor", length=4, width=1.0)

    ax.grid(True, which="major", color=GRID, linewidth=0.9, alpha=0.9)
    ax.grid(True, which="minor", axis="y", color=GRID, linewidth=0.55, alpha=0.45)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(
        loc="upper center",
        ncol=3,
        frameon=False,
        fontsize=18,
        handlelength=2.2,
        columnspacing=1.2,
        borderaxespad=0.25,
    )

    export_static(fig, stem)
    plt.close(fig)


def main() -> None:
    set_talk_style()
    make_plot("noise4a", "D1_noise4a_relative_error")
    make_plot("noise5a", "D2_noise5a_relative_error")


if __name__ == "__main__":
    main()
