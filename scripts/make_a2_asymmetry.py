"""A2: recompute XYZ and AET coherence while interpolating six MOSA ASDs."""

from __future__ import annotations

import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from animation_utils import save_h264_and_gif
from common import BLUE, GRID, INK, MID, ORANGE, PURPLE, ROOT, WHITE, quiet_axes, set_talk_style
from lisa_covariance import (
    OMS_ASD_REALISTIC,
    OMS_ASD_SYMMETRIC,
    TM_ASD_REALISTIC,
    TM_ASD_SYMMETRIC,
    aet_covariance,
    coherence,
    xyz_covariance,
)


FPS = 25
DURATION_SECONDS = 12
N_FRAMES = FPS * DURATION_SECONDS


def _schedule() -> np.ndarray:
    t = np.arange(N_FRAMES) / FPS
    alpha = np.zeros_like(t)
    up = t < 8.0
    hold = (t >= 8.0) & (t < 10.0)
    down = t >= 10.0
    alpha[up] = 0.5 - 0.5 * np.cos(np.pi * t[up] / 8.0)
    alpha[hold] = 1.0
    tau = (t[down] - 10.0) / 2.0
    alpha[down] = 0.5 + 0.5 * np.cos(np.pi * tau)
    return alpha


def main() -> None:
    set_talk_style()
    alpha = _schedule()
    freq = np.geomspace(1.0e-4, 1.2e-1, 800)

    xyz_values = np.empty((N_FRAMES, 3, freq.size))
    aet_values = np.empty_like(xyz_values)
    for frame, value in enumerate(alpha):
        # The continuous dial interpolates the six underlying ASD levels, then
        # recomputes the complete PyTDI-projected covariance.  No coherence
        # curves are interpolated between endpoint figures.
        tm_asd = (1.0 - value) * TM_ASD_SYMMETRIC + value * TM_ASD_REALISTIC
        oms_asd = (1.0 - value) * OMS_ASD_SYMMETRIC + value * OMS_ASD_REALISTIC
        xyz = xyz_covariance(freq, tm_asd, oms_asd)
        aet = aet_covariance(xyz)
        xyz_values[frame] = np.stack(list(coherence(xyz).values()))
        aet_values[frame] = np.stack(list(coherence(aet).values()))

    fig, axes = plt.subplots(1, 2, figsize=(12.8, 7.2))
    fig.subplots_adjust(left=0.075, right=0.98, top=0.94, bottom=0.23, wspace=0.24)
    colors = [BLUE, ORANGE, PURPLE]
    styles = ["-", "--", ":"]
    labels_xyz = [r"$X$–$Y$", r"$Y$–$Z$", r"$X$–$Z$"]
    labels_aet = [r"$A$–$E$", r"$E$–$T$", r"$A$–$T$"]
    lines: list[list[Line2D]] = [[], []]
    for panel, (ax, labels) in enumerate(zip(axes, (labels_xyz, labels_aet), strict=True)):
        for color, style, label in zip(colors, styles, labels, strict=True):
            line, = ax.semilogx(freq, np.zeros_like(freq), color=color, ls=style, lw=2.7, label=label)
            lines[panel].append(line)
        ax.set_xlim(freq.min(), freq.max())
        ax.set_xlabel("frequency [Hz]")
        ax.set_ylabel("magnitude-squared coherence")
        quiet_axes(ax)
        ax.legend(loc="upper left", ncol=3, frameon=False, handlelength=2.4, columnspacing=1.1)
    axes[0].set_ylim(0.0, 0.37)
    axes[1].set_ylim(0.0, 0.075)
    axes[0].text(0.98, 0.93, "XYZ basis", transform=axes[0].transAxes, ha="right", va="top", fontsize=18, fontweight="bold")
    axes[1].text(0.98, 0.93, "AET basis · zoom", transform=axes[1].transAxes, ha="right", va="top", fontsize=18, fontweight="bold")

    slider = fig.add_axes([0.31, 0.035, 0.38, 0.085])
    slider.set_xlim(0.0, 1.0)
    slider.set_ylim(-0.7, 0.7)
    slider.axis("off")
    slider.plot([0.0, 1.0], [0.0, 0.0], color=GRID, lw=9, solid_capstyle="round")
    slider.plot([0.0, 1.0], [0.0, 0.0], color=MID, lw=1.4)
    slider.text(0.0, -0.55, "symmetric", ha="center", va="top", fontsize=13, color=MID)
    slider.text(1.0, -0.55, "noise5a", ha="center", va="top", fontsize=13, color=MID)
    knob, = slider.plot([0.0], [0.0], marker="o", ms=14, color=ORANGE, markeredgecolor=INK, markeredgewidth=1.2)
    readout = slider.text(0.5, 0.52, "", ha="center", va="bottom", fontsize=16, fontweight="bold")

    def update(frame: int):
        for index in range(3):
            lines[0][index].set_ydata(xyz_values[frame, index])
            lines[1][index].set_ydata(aet_values[frame, index])
        knob.set_data([alpha[frame]], [0.0])
        readout.set_text(f"MOSA asymmetry  {100.0 * alpha[frame]:.0f}%")
        return [*lines[0], *lines[1], knob, readout]

    anim = animation.FuncAnimation(fig, update, frames=N_FRAMES, interval=1000 / FPS, blit=False)
    save_h264_and_gif(anim, ROOT / "A2_asymmetry.mp4", ROOT / "A2_asymmetry.gif", fps=FPS)
    update(int(np.argmax(alpha)))
    fig.savefig(ROOT / "A2_asymmetry.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
