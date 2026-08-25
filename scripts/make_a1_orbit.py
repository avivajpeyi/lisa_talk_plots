"""A1: ESA-orbit arm breathing and the corresponding drifting TDI nulls."""

from __future__ import annotations

from pathlib import Path

import h5py
import matplotlib.animation as animation
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle
from scipy.interpolate import CubicSpline

from animation_utils import save_h264_and_gif
from common import BLUE, GRID, INK, LIGHT, MID, ORANGE, ROOT, WHITE, quiet_axes, set_talk_style


ORBIT_FILE = Path(
    "/Users/avi/Documents/projects/wdm_psd/lisa_data_generation/noise2a/orbits.h5"
)
SECONDS_PER_DAY = 86400.0
SECONDS_PER_YEAR = 365.25 * SECONDS_PER_DAY
C_LIGHT = 299_792_458.0
FLEX_EXAGGERATION = 8.0
FPS = 25
DURATION_SECONDS = 15
N_FRAMES = FPS * DURATION_SECONDS


def _orbit_arm_lengths() -> tuple[np.ndarray, np.ndarray]:
    with h5py.File(ORBIT_FILE, "r") as hdf:
        dt = float(hdf.attrs["dt"])
        ltt = np.asarray(hdf["tcb/ltt"])
    days = np.arange(ltt.shape[0]) * dt / SECONDS_PER_DAY
    index = {12: 0, 23: 1, 31: 2, 13: 3, 32: 4, 21: 5}
    arms = C_LIGHT * np.stack(
        [
            0.5 * (ltt[:, index[12]] + ltt[:, index[21]]),
            0.5 * (ltt[:, index[23]] + ltt[:, index[32]]),
            0.5 * (ltt[:, index[31]] + ltt[:, index[13]]),
        ],
        axis=1,
    )
    keep = days <= 367.0
    return days[keep], arms[keep]


def _triangle_from_sides(sides: np.ndarray) -> np.ndarray:
    """Coordinates for sides L12, L23, L31, centred on the origin."""
    l12, l23, l31 = sides
    p1 = np.asarray([-0.5 * l12, 0.0])
    p2 = np.asarray([0.5 * l12, 0.0])
    x3 = (l31**2 - l23**2) / (2.0 * l12)
    y3 = np.sqrt(max(l31**2 - (x3 + 0.5 * l12) ** 2, 0.0))
    points = np.stack([p1, p2, np.asarray([x3, y3])])
    return points - points.mean(axis=0, keepdims=True)


def _transfer(freq: np.ndarray, mean_arm_m: float) -> np.ndarray:
    """Equal-delay X2 transfer factor used by the existing analytic model."""
    x = 2.0 * np.pi * (mean_arm_m / C_LIGHT) * freq
    value = 16.0 * np.sin(x) ** 2 * np.sin(2.0 * x) ** 2
    return np.maximum(value, 3.0e-8)


def main() -> None:
    set_talk_style()
    source_days, source_arms = _orbit_arm_lengths()
    frame_days = np.arange(N_FRAMES) / N_FRAMES * 365.25
    splines = [CubicSpline(source_days, source_arms[:, i]) for i in range(3)]
    arms = np.stack([spline(frame_days) for spline in splines], axis=1)
    nominal = float(np.mean(arms))
    display_arms = nominal + FLEX_EXAGGERATION * (arms - nominal)
    display_arms = np.maximum(display_arms, 0.65 * nominal)
    mean_arm = arms.mean(axis=1)

    freq = np.geomspace(8.0e-3, 1.15e-1, 1600)
    nominal_transfer = _transfer(freq, nominal)
    null_orders = np.arange(1, 4)
    null_tracks = C_LIGHT * null_orders[None, :] / (4.0 * mean_arm[:, None])
    # The equal-delay X2 factor has the 0.03, 0.06, 0.09 Hz sequence.
    null_lo = null_tracks.min(axis=0)
    null_hi = null_tracks.max(axis=0)

    fig = plt.figure(figsize=(12.8, 7.2), constrained_layout=True)
    grid = fig.add_gridspec(1, 2, width_ratios=[1.02, 1.18])
    ax_const = fig.add_subplot(grid[0, 0])
    ax_tf = fig.add_subplot(grid[0, 1])

    ax_const.set_aspect("equal")
    ax_const.axis("off")
    scale = 0.83 * max(
        np.max(np.abs(_triangle_from_sides(frame_sides))) for frame_sides in display_arms
    )
    ax_const.set_xlim(-1.45 * scale, 1.45 * scale)
    ax_const.set_ylim(-1.15 * scale, 1.55 * scale)
    arm_lines = [
        Line2D([], [], color=BLUE, lw=5.0, solid_capstyle="round", zorder=1)
        for _ in range(3)
    ]
    for line in arm_lines:
        ax_const.add_line(line)
    craft = [Circle((0, 0), 0.055 * scale, facecolor=WHITE, edgecolor=INK, lw=2.4, zorder=3) for _ in range(3)]
    craft_labels = [ax_const.text(0, 0, str(i), ha="center", va="center", fontsize=17, fontweight="bold", zorder=4) for i in (1, 2, 3)]
    for circle in craft:
        ax_const.add_patch(circle)
    day_text = ax_const.text(
        0.02,
        0.98,
        "",
        transform=ax_const.transAxes,
        ha="left",
        va="top",
        fontsize=18,
        fontweight="bold",
    )
    ax_const.text(
        0.02,
        0.08,
        f"arm flex shown ×{FLEX_EXAGGERATION:g}",
        transform=ax_const.transAxes,
        ha="left",
        va="bottom",
        fontsize=14,
        color=MID,
    )

    inset = ax_const.inset_axes([0.08, 0.02, 0.84, 0.25])
    arm_colors = [BLUE, ORANGE, INK]
    arm_styles = ["-", "--", ":"]
    for i, (color, style) in enumerate(zip(arm_colors, arm_styles, strict=True)):
        inset.plot(frame_days, arms[:, i] / 1e9, color=color, ls=style, lw=1.7)
    arm_dots = [inset.plot([], [], marker="o", ms=6, color=c, ls="none")[0] for c in arm_colors]
    inset.set_xlim(0.0, 365.25)
    inset.set_ylabel("arm [Gm]", fontsize=12)
    inset.set_xlabel("mission day", fontsize=12)
    inset.tick_params(labelsize=10)
    inset.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.2f"))
    inset.grid(True, color=GRID, lw=0.7)
    inset.spines[["top", "right"]].set_visible(False)

    ax_tf.loglog(freq, nominal_transfer, color=GRID, lw=3.0, label="nominal")
    current_tf, = ax_tf.loglog(freq, nominal_transfer, color=ORANGE, lw=2.8)
    for lo, hi in zip(null_lo, null_hi, strict=True):
        ax_tf.axvspan(lo, hi, color=BLUE, alpha=0.18, lw=0)
    null_lines = [ax_tf.axvline(null_tracks[0, k], color=BLUE, lw=2.0, ls=(0, (4, 3))) for k in range(3)]
    ax_tf.set_xlim(freq.min(), freq.max())
    ax_tf.set_ylim(2.5e-8, 20.0)
    ax_tf.set_xlabel("frequency [Hz]")
    ax_tf.set_ylabel("relative TDI transfer power")
    quiet_axes(ax_tf)
    ax_tf.legend(
        handles=[
            Line2D([0], [0], color=GRID, lw=3, label="nominal arms"),
            Line2D([0], [0], color=ORANGE, lw=3, label="current arms"),
            Line2D([0], [0], color=BLUE, lw=2, ls=(0, (4, 3)), label="current nulls"),
        ],
        loc="upper right",
        frameon=False,
    )

    edges = ((0, 1), (1, 2), (2, 0))

    def update(index: int):
        points = _triangle_from_sides(display_arms[index])
        # Reserve the lower quarter of the left panel for the real-unit inset.
        points[:, 1] += 0.34 * scale
        for line, (i, j) in zip(arm_lines, edges, strict=True):
            line.set_data([points[i, 0], points[j, 0]], [points[i, 1], points[j, 1]])
        for circle, label, point in zip(craft, craft_labels, points, strict=True):
            circle.center = tuple(point)
            label.set_position(tuple(point))
        day_text.set_text(f"mission day {frame_days[index]:.0f}")
        for dot, value in zip(arm_dots, arms[index], strict=True):
            dot.set_data([frame_days[index]], [value / 1e9])
        current_tf.set_ydata(_transfer(freq, mean_arm[index]))
        for line, value in zip(null_lines, null_tracks[index], strict=True):
            line.set_xdata([value, value])
        return [*arm_lines, *craft, *craft_labels, day_text, *arm_dots, current_tf, *null_lines]

    anim = animation.FuncAnimation(fig, update, frames=N_FRAMES, interval=1000 / FPS, blit=False)
    save_h264_and_gif(anim, ROOT / "A1_orbit.mp4", ROOT / "A1_orbit.gif", fps=FPS)
    informative = int(np.argmax(np.ptp(arms, axis=1)))
    update(informative)
    fig.savefig(ROOT / "A1_orbit.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
