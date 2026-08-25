"""A4: controlled toy of arm-length and per-MOSA symmetry breaking.

The animation follows a closed loop in two control variables:

    ideal -> unequal arms -> unequal arms + unequal MOSAs
          -> unequal MOSAs -> ideal.

Arm delays interpolate from a common value to the most unequal snapshot in the
ESA orbit archive.  TM and OMS ASDs interpolate from the symmetric noise4a
levels to the six realistic noise5a levels.  The full PyTDI covariance and both
sets of squared coherences are recomputed at every frame.
"""

from __future__ import annotations

from pathlib import Path

import h5py
import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle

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


ORBIT_FILE = Path(
    "/Users/avi/Documents/projects/wdm_psd/lisa_data_generation/noise2a/orbits.h5"
)
C_LIGHT = 299_792_458.0
FLEX_EXAGGERATION = 6.0
FPS = 25
DURATION_SECONDS = 16
N_FRAMES = FPS * DURATION_SECONDS


def _ease(value: np.ndarray) -> np.ndarray:
    return 0.5 - 0.5 * np.cos(np.pi * value)


def _closed_control_path() -> tuple[np.ndarray, np.ndarray]:
    phase = 4.0 * np.arange(N_FRAMES) / N_FRAMES
    arm = np.zeros(N_FRAMES)
    mosa = np.zeros(N_FRAMES)
    for segment in range(4):
        mask = (phase >= segment) & (phase < segment + 1)
        local = _ease(phase[mask] - segment)
        if segment == 0:
            arm[mask] = local
        elif segment == 1:
            arm[mask] = 1.0
            mosa[mask] = local
        elif segment == 2:
            arm[mask] = 1.0 - local
            mosa[mask] = 1.0
        else:
            mosa[mask] = 1.0 - local
    return arm, mosa


def _endpoint_ltts() -> tuple[np.ndarray, np.ndarray]:
    with h5py.File(ORBIT_FILE, "r") as hdf:
        all_ltt = np.asarray(hdf["tcb/ltt"])
    physical_arms = _undirected_arms(all_ltt)
    endpoint = all_ltt[int(np.argmax(np.ptp(physical_arms, axis=1)))]
    equal = np.repeat(float(np.mean(endpoint)), 6)
    return equal, endpoint


def _undirected_arms(ltt: np.ndarray) -> np.ndarray:
    ltt = np.atleast_2d(ltt)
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
    arm_control, mosa_control = _closed_control_path()
    equal_ltt, unequal_ltt = _endpoint_ltts()
    ltts = (1.0 - arm_control[:, None]) * equal_ltt + arm_control[:, None] * unequal_ltt
    physical_arms = _undirected_arms(ltts)
    nominal_arm = float(np.mean(equal_ltt) * C_LIGHT)
    display_arms = nominal_arm + FLEX_EXAGGERATION * (physical_arms - nominal_arm)

    tm_asds = (
        (1.0 - mosa_control[:, None]) * TM_ASD_SYMMETRIC
        + mosa_control[:, None] * TM_ASD_REALISTIC
    )
    oms_asds = (
        (1.0 - mosa_control[:, None]) * OMS_ASD_SYMMETRIC
        + mosa_control[:, None] * OMS_ASD_REALISTIC
    )

    freq = np.geomspace(1.0e-4, 1.2e-1, 700)
    xyz_coherence = np.empty((N_FRAMES, 3, freq.size))
    aet_coherence = np.empty_like(xyz_coherence)
    for frame in range(N_FRAMES):
        xyz = xyz_covariance(freq, tm_asds[frame], oms_asds[frame], ltts=ltts[frame])
        xyz_coherence[frame] = np.stack(list(coherence(xyz).values()))
        aet_coherence[frame] = np.stack(list(coherence(aet_covariance(xyz)).values()))

    fig = plt.figure(figsize=(12.8, 7.2))
    grid = fig.add_gridspec(
        1,
        3,
        width_ratios=[0.88, 1.12, 1.12],
        left=0.035,
        right=0.985,
        top=0.94,
        # Reserve a clean lower band for the two physical control variables.
        # The separation is deliberately generous because this asset is shown
        # at lecture-theatre scale and the frequency labels must not collide
        # with the controls.
        bottom=0.30,
        wspace=0.26,
    )
    ax_toy = fig.add_subplot(grid[0, 0])
    ax_xyz = fig.add_subplot(grid[0, 1])
    ax_aet = fig.add_subplot(grid[0, 2])

    ax_toy.set_aspect("equal")
    ax_toy.axis("off")
    scale = 0.86 * max(
        np.max(np.abs(_triangle_from_sides(frame_sides))) for frame_sides in display_arms
    )
    ax_toy.set_xlim(-1.35 * scale, 1.35 * scale)
    ax_toy.set_ylim(-1.03 * scale, 1.56 * scale)
    ax_toy.text(
        0.02,
        0.98,
        "controlled toy",
        transform=ax_toy.transAxes,
        ha="left",
        va="top",
        fontsize=18,
        fontweight="bold",
    )
    ax_toy.text(
        0.02,
        0.06,
        f"arm shape shown ×{FLEX_EXAGGERATION:g}",
        transform=ax_toy.transAxes,
        ha="left",
        va="bottom",
        fontsize=12.5,
        color=MID,
    )

    arm_lines = [
        Line2D([], [], color=BLUE, lw=4.7, solid_capstyle="round", zorder=1)
        for _ in range(3)
    ]
    for line in arm_lines:
        ax_toy.add_line(line)
    craft = [
        Circle((0, 0), 0.082 * scale, facecolor=WHITE, edgecolor=INK, lw=2.0, zorder=3)
        for _ in range(3)
    ]
    craft_labels = [
        ax_toy.text(0, 0, str(i), ha="center", va="center", fontsize=12, fontweight="bold", zorder=4)
        for i in (1, 2, 3)
    ]
    for circle in craft:
        ax_toy.add_patch(circle)

    # Six MOSAs, ordered [12, 23, 31, 13, 32, 21].  Each marker sits near its
    # emitting spacecraft on the corresponding arm; marker area shows its
    # current relative noise level.
    mosa_pairs = ((0, 1), (1, 2), (2, 0), (0, 2), (2, 1), (1, 0))
    mosa_dots = [
        ax_toy.plot([], [], marker="o", ls="none", color=ORANGE, markeredgecolor=INK, markeredgewidth=0.8, zorder=5)[0]
        for _ in range(6)
    ]
    ax_toy.text(0.50, 0.15, "six MOSAs", transform=ax_toy.transAxes, ha="center", va="center", fontsize=13.5, color=MID)

    colors = [BLUE, ORANGE, PURPLE]
    styles = ["-", "--", ":"]
    chart_lines: list[list[Line2D]] = [[], []]
    for panel, (ax, labels, panel_label) in enumerate(
        (
            (ax_xyz, [r"$X$–$Y$", r"$Y$–$Z$", r"$X$–$Z$"], "XYZ squared coherence"),
            (ax_aet, [r"$A$–$E$", r"$E$–$T$", r"$A$–$T$"], "AET squared coherence"),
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

    slider_arm = fig.add_axes([0.29, 0.060, 0.26, 0.060])
    slider_mosa = fig.add_axes([0.61, 0.060, 0.26, 0.060])
    sliders = []
    for ax, label in ((slider_arm, "arm-length inequality"), (slider_mosa, "MOSA-noise inequality")):
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(-0.8, 0.8)
        ax.axis("off")
        ax.plot([0.0, 1.0], [0.0, 0.0], color=GRID, lw=9, solid_capstyle="round")
        ax.plot([0.0, 1.0], [0.0, 0.0], color=MID, lw=1.3)
        ax.text(0.5, 0.58, label, ha="center", va="bottom", fontsize=14.5, fontweight="bold")
        ax.text(0.0, -0.52, "equal", ha="center", va="top", fontsize=11.5, color=MID)
        ax.text(1.0, -0.52, "unequal", ha="center", va="top", fontsize=11.5, color=MID)
        knob, = ax.plot([0.0], [0.0], marker="o", ms=13, color=ORANGE, markeredgecolor=INK, markeredgewidth=1.0)
        sliders.append(knob)

    edges = ((0, 1), (1, 2), (2, 0))
    # Visual marker sizes are normalised to the two endpoints; the analytic
    # covariance always uses the actual interpolated TM and OMS ASD values.
    combined_endpoint = np.sqrt(
        0.5 * (TM_ASD_REALISTIC / TM_ASD_SYMMETRIC) ** 2
        + 0.5 * (OMS_ASD_REALISTIC / OMS_ASD_SYMMETRIC) ** 2
    )
    endpoint_scaled = (combined_endpoint - combined_endpoint.min()) / np.ptp(combined_endpoint)

    def update(frame: int):
        points = _triangle_from_sides(display_arms[frame])
        points[:, 1] += 0.10 * scale
        for line, (i, j) in zip(arm_lines, edges, strict=True):
            line.set_data([points[i, 0], points[j, 0]], [points[i, 1], points[j, 1]])
        for circle, label, point in zip(craft, craft_labels, points, strict=True):
            circle.center = tuple(point)
            label.set_position(tuple(point))
        for index, (dot, (emitter, receiver)) in enumerate(zip(mosa_dots, mosa_pairs, strict=True)):
            position = 0.82 * points[emitter] + 0.18 * points[receiver]
            dot.set_data([position[0]], [position[1]])
            relative = (1.0 - mosa_control[frame]) * 0.5 + mosa_control[frame] * endpoint_scaled[index]
            dot.set_markersize(7.0 + 7.5 * relative)
        for index in range(3):
            chart_lines[0][index].set_ydata(xyz_coherence[frame, index])
            chart_lines[1][index].set_ydata(aet_coherence[frame, index])
        sliders[0].set_data([arm_control[frame]], [0.0])
        sliders[1].set_data([mosa_control[frame]], [0.0])
        return [
            *arm_lines,
            *craft,
            *craft_labels,
            *mosa_dots,
            *chart_lines[0],
            *chart_lines[1],
            *sliders,
        ]

    anim = animation.FuncAnimation(fig, update, frames=N_FRAMES, interval=1000 / FPS, blit=False)
    save_h264_and_gif(
        anim,
        ROOT / "A4_symmetry_breaking.mp4",
        ROOT / "A4_symmetry_breaking.gif",
        fps=FPS,
    )
    update(N_FRAMES // 2)
    fig.savefig(ROOT / "A4_symmetry_breaking.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
