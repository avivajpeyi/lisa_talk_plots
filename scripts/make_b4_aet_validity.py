"""B4: slide-scale schematic of the symmetry argument behind AET."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

from common import BLUE, GRID, INK, LIGHT, MID, ORANGE, PURPLE, WHITE, export_static, set_talk_style


def _arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float]) -> None:
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=20,
            lw=2.2,
            color=MID,
        )
    )


def _orbit_stage(ax: plt.Axes) -> None:
    points = {1: (0.145, 0.73), 2: (0.055, 0.43), 3: (0.235, 0.43)}
    for a, b in ((1, 2), (2, 3), (3, 1)):
        p, q = points[a], points[b]
        ax.plot([p[0], q[0]], [p[1], q[1]], color=BLUE, lw=4.5, solid_capstyle="round")
        for start, end in ((p, q), (q, p)):
            sx = start[0] + 0.27 * (end[0] - start[0])
            sy = start[1] + 0.27 * (end[1] - start[1])
            ex = start[0] + 0.73 * (end[0] - start[0])
            ey = start[1] + 0.73 * (end[1] - start[1])
            ax.add_patch(
                FancyArrowPatch(
                    (sx, sy),
                    (ex, ey),
                    arrowstyle="-|>",
                    mutation_scale=10,
                    lw=1.4,
                    color=WHITE,
                )
            )
    for number, point in points.items():
        ax.add_patch(Circle(point, 0.027, facecolor=WHITE, edgecolor=INK, lw=2.0, zorder=3))
        ax.text(*point, str(number), ha="center", va="center", fontsize=14, fontweight="bold", zorder=4)
    ax.text(0.145, 0.84, "instrument symmetry", ha="center", va="center", fontsize=20, fontweight="bold")
    ax.text(0.145, 0.31, "equal arms", ha="center", va="center", fontsize=17, color=INK)
    ax.text(0.145, 0.25, "identical MOSA noise", ha="center", va="center", fontsize=17, color=INK)


def _xyz_stage(ax: plt.Axes) -> None:
    ax.text(0.49, 0.84, "XYZ channels", ha="center", va="center", fontsize=20, fontweight="bold")
    ys = [0.69, 0.56, 0.43]
    labels = ["X", "Y", "Z"]
    for y, label in zip(ys, labels, strict=True):
        ax.add_patch(
            FancyBboxPatch(
                (0.405, y - 0.052),
                0.17,
                0.104,
                boxstyle="round,pad=0.012,rounding_size=0.018",
                facecolor=WHITE,
                edgecolor=INK,
                lw=1.8,
            )
        )
        ax.text(0.49, y, label, ha="center", va="center", fontsize=21, fontweight="bold")
    # Repeated crossing traces encode shared arms without claiming exact TDI algebra.
    for source_y in [0.69, 0.56, 0.43]:
        for target_y in ys:
            ax.plot([0.36, 0.405], [source_y, target_y], color=BLUE, alpha=0.22, lw=1.6)
    ax.text(0.49, 0.31, "correlated, with cyclic symmetry", ha="center", va="center", fontsize=17)
    ax.text(0.49, 0.25, "X  ↔  Y  ↔  Z", ha="center", va="center", fontsize=18, color=MID)


def _aet_stage(ax: plt.Axes) -> None:
    ax.text(0.835, 0.84, "AET noise modes", ha="center", va="center", fontsize=20, fontweight="bold")
    colors = [BLUE, ORANGE, PURPLE]
    labels = ["A", "E", "T"]
    subtitles = ["difference", "difference", "common"]
    ys = [0.69, 0.56, 0.43]
    for y, color, label, subtitle in zip(ys, colors, labels, subtitles, strict=True):
        ax.add_patch(
            FancyBboxPatch(
                (0.735, y - 0.052),
                0.20,
                0.104,
                boxstyle="round,pad=0.012,rounding_size=0.018",
                facecolor=WHITE,
                edgecolor=color,
                lw=2.4,
            )
        )
        ax.text(0.765, y, label, ha="center", va="center", fontsize=21, fontweight="bold", color=color)
        ax.text(0.855, y, subtitle, ha="center", va="center", fontsize=16, color=INK)
    ax.text(0.835, 0.31, "fixed AET rotation", ha="center", va="center", fontsize=18)
    ax.text(0.835, 0.25, "selects the noise eigenmodes", ha="center", va="center", fontsize=17, color=MID)

    ax.add_patch(
        FancyBboxPatch(
            (0.748, 0.135),
            0.174,
            0.062,
            boxstyle="round,pad=0.010,rounding_size=0.014",
            facecolor=LIGHT,
            edgecolor="none",
        )
    )
    ax.text(0.835, 0.166, "squared coherence = 0", ha="center", va="center", fontsize=16.5, fontweight="bold")


def main() -> None:
    set_talk_style()
    fig, ax = plt.subplots(figsize=(10.8, 5.9), constrained_layout=True)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")
    _orbit_stage(ax)
    _arrow(ax, (0.285, 0.56), (0.37, 0.56))
    _xyz_stage(ax)
    _arrow(ax, (0.61, 0.56), (0.70, 0.56))
    _aet_stage(ax)

    # The condition boundary is the scientific point of the talk.
    ax.add_patch(
        FancyBboxPatch(
            (0.045, 0.012),
            0.91,
            0.100,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor="#FFF3E8",
            edgecolor=ORANGE,
            lw=2.0,
        )
    )
    ax.text(
        0.50,
        0.062,
        "unequal arms or unequal MOSA noise break the symmetry\nAET is no longer guaranteed diagonal",
        ha="center",
        va="center",
        fontsize=16,
        fontweight="bold",
        color=INK,
    )
    export_static(fig, "B4_aet_validity")
    plt.close(fig)


if __name__ == "__main__":
    main()
