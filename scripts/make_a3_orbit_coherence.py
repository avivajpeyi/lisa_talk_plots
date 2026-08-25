"""A3: ESA orbit, XYZ coherence, and AET coherence on one clock.

The only animated variable is physical mission time.  At every frame the six
directed ESA light-travel times are interpolated, the full second-generation
XYZ covariance is recomputed from the six realistic noise5a MOSA spectra, and
that full covariance is rotated to AET before calculating squared coherence.
"""

from __future__ import annotations

from pathlib import Path

import h5py
import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle
from scipy.interpolate import CubicSpline

from animation_utils import save_h264_and_gif
from common import BLUE, GRID, INK, MID, ORANGE, PURPLE, ROOT, WHITE, quiet_axes, set_talk_style
from lisa_covariance import (
    OMS_ASD_REALISTIC,
    TM_ASD_REALISTIC,
    aet_covariance,
    coherence,
    xyz_covariance,
)


ORBIT_FILE = Path(
    "/Users/avi/Documents/projects/wdm_psd/lisa_data_generation/noise2a/orbits.h5"
)
C_LIGHT = 299_792_458.0
SECONDS_PER_DAY = 86400.0
FLEX_EXAGGERATION = 8.0
FPS = 25
DURATION_SECONDS = 15
N_FRAMES = FPS * DURATION_SECONDS


def _load_directed_ltts() -> tuple[np.ndarray, np.ndarray]:
    with h5py.File(ORBIT_FILE, "r") as hdf:
        dt = float(hdf.attrs["dt"])
        ltt = np.asarray(hdf["tcb/ltt"])
    days = np.arange(ltt.shape[0]) * dt / SECONDS_PER_DAY
    keep = days <= 367.0
    return days[keep], ltt[keep]


def _undirected_arms(ltt: np.ndarray) -> np.ndarray:
    """Return L12, L23, L31 in metres from directed link delays."""
    # Stored order is [12, 23, 31, 13, 32, 21].
    return C_LIGHT * np.stack(
        [0.5 * (ltt[:, 0] + ltt[:, 5]), 0.5 * (ltt[:, 1] + ltt[:, 4]), 0.5 * (ltt[:, 2] + ltt[:, 3])],
        axis=1,
    )


def _triangle_from_sides(sides: np.ndarray) -> np.ndarray:
    l12, l23, l31 = sides
    p1 = np.asarray([-0.5 * l12, 0.0])
    p2 = np.asarray([0.5 * l12, 0.0])
    x3 = (l31**2 - l23**2) / (2.0 * l12)
    y3 = np.sqrt(max(l31**2 - (x3 + 0.5 * l12) ** 2, 0.0))
    points = np.stack([p1, p2, np.asarray([x3, y3])])
    return points - points.mean(axis=0, keepdims=True)


def main() -> None:
    set_talk_style()
    source_days, source_ltt = _load_directed_ltts()
    frame_days = np.arange(N_FRAMES) / N_FRAMES * 365.25
    ltt = np.stack(
        [CubicSpline(source_days, source_ltt[:, index])(frame_days) for index in range(6)],
        axis=1,
    )
    physical_arms = _undirected_arms(ltt)
    nominal = float(np.mean(physical_arms))
    display_arms = nominal + FLEX_EXAGGERATION * (physical_arms - nominal)
    display_arms = np.maximum(display_arms, 0.65 * nominal)

    freq = np.geomspace(1.0e-4, 1.2e-1, 700)
    xyz_coherence = np.empty((N_FRAMES, 3, freq.size))
    aet_coherence = np.empty_like(xyz_coherence)
    for frame in range(N_FRAMES):
        xyz = xyz_covariance(
            freq,
            TM_ASD_REALISTIC,
            OMS_ASD_REALISTIC,
            ltts=ltt[frame],
        )
        aet = aet_covariance(xyz)
        xyz_coherence[frame] = np.stack(list(coherence(xyz).values()))
        aet_coherence[frame] = np.stack(list(coherence(aet).values()))

    fig = plt.figure(figsize=(12.8, 7.2))
    grid = fig.add_gridspec(
        1,
        3,
        width_ratios=[0.82, 1.16, 1.16],
        left=0.035,
        right=0.985,
        top=0.94,
        bottom=0.14,
        wspace=0.28,
    )
    ax_orbit = fig.add_subplot(grid[0, 0])
    ax_xyz = fig.add_subplot(grid[0, 1])
    ax_aet = fig.add_subplot(grid[0, 2])

    ax_orbit.set_aspect("equal")
    ax_orbit.axis("off")
    scale = 0.86 * max(
        np.max(np.abs(_triangle_from_sides(frame_sides))) for frame_sides in display_arms
    )
    ax_orbit.set_xlim(-1.38 * scale, 1.38 * scale)
    ax_orbit.set_ylim(-1.12 * scale, 1.52 * scale)
    arm_lines = [
        Line2D([], [], color=BLUE, lw=4.6, solid_capstyle="round", zorder=1)
        for _ in range(3)
    ]
    for line in arm_lines:
        ax_orbit.add_line(line)
    craft = [
        Circle((0, 0), 0.085 * scale, facecolor=WHITE, edgecolor=INK, lw=2.0, zorder=3)
        for _ in range(3)
    ]
    craft_labels = [
        ax_orbit.text(0, 0, str(i), ha="center", va="center", fontsize=12, fontweight="bold", zorder=4)
        for i in (1, 2, 3)
    ]
    for circle in craft:
        ax_orbit.add_patch(circle)
    day_text = ax_orbit.text(
        0.02,
        0.98,
        "",
        transform=ax_orbit.transAxes,
        ha="left",
        va="top",
        fontsize=18,
        fontweight="bold",
    )
    ax_orbit.text(
        0.02,
        0.05,
        f"arm flex shown ×{FLEX_EXAGGERATION:g}",
        transform=ax_orbit.transAxes,
        ha="left",
        va="bottom",
        fontsize=13,
        color=MID,
    )

    colors = [BLUE, ORANGE, PURPLE]
    styles = ["-", "--", ":"]
    xyz_labels = [r"$X$–$Y$", r"$Y$–$Z$", r"$X$–$Z$"]
    aet_labels = [r"$A$–$E$", r"$E$–$T$", r"$A$–$T$"]
    chart_lines: list[list[Line2D]] = [[], []]
    for panel, (ax, labels, panel_label) in enumerate(
        (
            (ax_xyz, xyz_labels, "XYZ squared coherence"),
            (ax_aet, aet_labels, "AET squared coherence"),
        )
    ):
        for color, style, label in zip(colors, styles, labels, strict=True):
            line, = ax.semilogx(freq, np.zeros_like(freq), color=color, ls=style, lw=2.5, label=label)
            chart_lines[panel].append(line)
        ax.set_xlim(freq.min(), freq.max())
        ax.set_ylim(0.0, 1.02)
        ax.set_xlabel("frequency [Hz]")
        ax.set_ylabel("squared coherence")
        quiet_axes(ax)
        ax.text(
            0.98,
            0.97,
            panel_label,
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=17,
            fontweight="bold",
            bbox={"facecolor": WHITE, "edgecolor": "none", "alpha": 0.88, "pad": 2},
        )
        ax.legend(
            loc="upper left",
            bbox_to_anchor=(0.0, 0.91),
            ncol=3,
            frameon=False,
            handlelength=2.1,
            columnspacing=0.9,
            fontsize=12,
        )

    edges = ((0, 1), (1, 2), (2, 0))

    def update(frame: int):
        points = _triangle_from_sides(display_arms[frame])
        points[:, 1] += 0.10 * scale
        for line, (i, j) in zip(arm_lines, edges, strict=True):
            line.set_data([points[i, 0], points[j, 0]], [points[i, 1], points[j, 1]])
        for circle, label, point in zip(craft, craft_labels, points, strict=True):
            circle.center = tuple(point)
            label.set_position(tuple(point))
        day_text.set_text(f"mission day {frame_days[frame]:.0f}")
        for index in range(3):
            chart_lines[0][index].set_ydata(xyz_coherence[frame, index])
            chart_lines[1][index].set_ydata(aet_coherence[frame, index])
        return [*arm_lines, *craft, *craft_labels, day_text, *chart_lines[0], *chart_lines[1]]

    anim = animation.FuncAnimation(fig, update, frames=N_FRAMES, interval=1000 / FPS, blit=False)
    save_h264_and_gif(
        anim,
        ROOT / "A3_orbit_coherence.mp4",
        ROOT / "A3_orbit_coherence.gif",
        fps=FPS,
    )
    informative = int(np.argmax(np.median(aet_coherence, axis=(1, 2))))
    update(informative)
    fig.savefig(ROOT / "A3_orbit_coherence.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
