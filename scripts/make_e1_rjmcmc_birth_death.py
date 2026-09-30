"""E1: a talk-scale RJMCMC birth/death explainer for overlapping signals.

This is a deliberately conceptual narrow-band time--frequency example.  It
shows the one fact the audience needs before the LISA application: a sampler
can move between models with different numbers of sources, provided the
reverse move exists.  It is not a source-recovery result or a LISA-response
simulation.
"""

from __future__ import annotations

import matplotlib.animation as animation
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from animation_utils import save_h264_and_gif
from common import BLUE, GRID, INK, MID, ORANGE, PURPLE, ROOT, WHITE, set_talk_style


FPS = 25
DURATION_SECONDS = 14
N_FRAMES = FPS * DURATION_SECONDS
SEED = 20260904


def _ease(value: float) -> float:
    value = float(np.clip(value, 0.0, 1.0))
    return 0.5 - 0.5 * np.cos(np.pi * value)


def _source_two_weight(time_s: float) -> tuple[float, str, str]:
    """Return source-two weight, active move, and presenter-facing status."""
    if time_s < 2.0:
        return 0.0, "", "structured power remains"
    if time_s < 4.5:
        return _ease((time_s - 2.0) / 2.5), "BIRTH", "propose another source"
    if time_s < 8.0:
        return 1.0, "", "two-source state"
    if time_s < 10.5:
        return 1.0 - _ease((time_s - 8.0) / 2.5), "DEATH", "the reverse move exists"
    return 0.0, "", "structured power remains"


def _track_power(
    frequency_grid: np.ndarray,
    track: np.ndarray,
    amplitude: float,
    width: float,
) -> np.ndarray:
    return amplitude * np.exp(-0.5 * ((frequency_grid - track[None, :]) / width) ** 2)


def main() -> None:
    set_talk_style()
    rng = np.random.default_rng(SEED)

    time = np.linspace(0.0, 1.0, 420)
    frequency = np.linspace(-1.10, 1.10, 230)
    frequency_grid = frequency[:, None]

    # Two nearby, slowly modulated tracks: recognisable as overlapping
    # narrow-band signals without claiming to simulate the full LISA response.
    track_1 = -0.18 + 0.28 * np.sin(2.0 * np.pi * time + 0.25) + 0.15 * time
    track_2 = 0.20 + 0.25 * np.sin(2.0 * np.pi * time + 2.65) - 0.10 * time
    ridge_1 = _track_power(frequency_grid, track_1, amplitude=1.35, width=0.055)
    ridge_2 = _track_power(frequency_grid, track_2, amplitude=1.08, width=0.055)

    noise = rng.normal(0.0, 0.16, size=(frequency.size, time.size))
    noise += 0.05 * np.sin(2.0 * np.pi * frequency_grid * 2.2 + 5.0 * time[None, :])
    data = noise + ridge_1 + ridge_2

    fig = plt.figure(figsize=(12.8, 7.2), facecolor=WHITE)
    grid = fig.add_gridspec(
        2,
        2,
        width_ratios=[3.25, 1.15],
        height_ratios=[1.28, 0.82],
        left=0.065,
        right=0.965,
        top=0.93,
        bottom=0.13,
        hspace=0.26,
        wspace=0.16,
    )
    ax_data = fig.add_subplot(grid[0, 0])
    ax_residual = fig.add_subplot(grid[1, 0], sharex=ax_data)
    ax_state = fig.add_subplot(grid[:, 1])

    extent = [0.0, 1.0, frequency.min(), frequency.max()]
    image_kwargs = dict(
        extent=extent,
        origin="lower",
        aspect="auto",
        cmap="Greys",
        vmin=-0.36,
        vmax=1.40,
        interpolation="bilinear",
    )
    ax_data.imshow(data, **image_kwargs)
    residual_image = ax_residual.imshow(noise + ridge_2, **image_kwargs)

    source_1_line, = ax_data.plot(time, track_1, color=ORANGE, lw=4.0, solid_capstyle="round")
    source_2_line, = ax_data.plot(time, track_2, color=BLUE, lw=4.0, solid_capstyle="round", alpha=0.0)

    for ax in (ax_data, ax_residual):
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(frequency.min(), frequency.max())
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color(INK)
        ax.tick_params(colors=INK, length=4)
        ax.set_yticks([-1.0, 0.0, 1.0])
        ax.set_ylabel("frequency offset [µHz]")

    ax_data.set_xticklabels([])
    ax_data.set_title("observed narrow-band data", loc="left", fontsize=20, fontweight="bold", pad=10)
    ax_residual.set_title("residual after subtracting the current model", loc="left", fontsize=18, pad=9)
    ax_residual.set_xlabel("time [mission fraction]")

    ax_state.set_xlim(0.0, 1.0)
    ax_state.set_ylim(0.0, 1.0)
    ax_state.axis("off")
    ax_state.text(0.50, 0.96, "model dimension", ha="center", va="top", fontsize=20, fontweight="bold")
    count_text = ax_state.text(0.50, 0.82, "K = 1 source", ha="center", va="center", fontsize=24, fontweight="bold", color=ORANGE)

    ax_state.add_line(Line2D([0.25, 0.75], [0.68, 0.68], color=ORANGE, lw=5.0, solid_capstyle="round"))
    ax_state.text(0.15, 0.68, r"$\theta_1$", ha="right", va="center", fontsize=22, color=ORANGE, fontweight="bold")
    source_2_state_line = Line2D([0.25, 0.75], [0.57, 0.57], color=BLUE, lw=5.0, solid_capstyle="round", alpha=0.0)
    ax_state.add_line(source_2_state_line)
    source_2_state_label = ax_state.text(0.15, 0.57, r"$\theta_2$", ha="right", va="center", fontsize=22, color=BLUE, fontweight="bold", alpha=0.0)

    ax_state.annotate(
        "",
        xy=(0.78, 0.41),
        xytext=(0.22, 0.41),
        arrowprops=dict(arrowstyle="-|>", color=GRID, lw=3.0, mutation_scale=18),
    )
    ax_state.annotate(
        "",
        xy=(0.22, 0.33),
        xytext=(0.78, 0.33),
        arrowprops=dict(arrowstyle="-|>", color=GRID, lw=3.0, mutation_scale=18),
    )
    birth_text = ax_state.text(0.50, 0.445, r"BIRTH  add $\theta_2$", ha="center", va="bottom", fontsize=17, color=MID, fontweight="bold")
    death_text = ax_state.text(0.50, 0.295, r"DEATH  remove $\theta_2$", ha="center", va="top", fontsize=17, color=MID, fontweight="bold")
    status_text = ax_state.text(0.50, 0.18, "structured power remains", ha="center", va="center", fontsize=17, color=INK)
    ax_state.text(
        0.50,
        0.045,
        "accept / reject balances fit, prior,\nproposal terms and Jacobian",
        ha="center",
        va="bottom",
        fontsize=14.5,
        color=MID,
        linespacing=1.25,
    )

    fig.text(
        0.065,
        0.035,
        "Conceptual illustration — not a LISA response simulation or source-recovery result",
        ha="left",
        va="bottom",
        fontsize=12.5,
        color=MID,
    )

    def update(frame: int) -> tuple[object, ...]:
        time_s = frame / FPS
        weight, move, status = _source_two_weight(time_s)
        residual = noise + (1.0 - weight) * ridge_2
        residual_image.set_data(residual)
        source_2_line.set_alpha(0.10 + 0.90 * weight if weight > 0.0 else 0.0)
        source_2_state_line.set_alpha(weight)
        source_2_state_label.set_alpha(weight)

        if weight < 0.48:
            count_text.set_text("K = 1 source")
            count_text.set_color(ORANGE)
        elif weight > 0.52:
            count_text.set_text("K = 2 sources")
            count_text.set_color(PURPLE)
        else:
            count_text.set_text("changing dimension")
            count_text.set_color(PURPLE)

        birth_text.set_color(ORANGE if move == "BIRTH" else MID)
        death_text.set_color(BLUE if move == "DEATH" else MID)
        status_text.set_text(status)
        status_text.set_color(PURPLE if move else INK)
        return (
            residual_image,
            source_1_line,
            source_2_line,
            source_2_state_line,
            source_2_state_label,
            count_text,
            birth_text,
            death_text,
            status_text,
        )

    anim = animation.FuncAnimation(fig, update, frames=N_FRAMES, interval=1000 / FPS, blit=False)
    save_h264_and_gif(
        anim,
        ROOT / "E1_rjmcmc_birth_death.mp4",
        ROOT / "E1_rjmcmc_birth_death.gif",
        fps=FPS,
    )
    update(int(6.0 * FPS))
    fig.savefig(ROOT / "E1_rjmcmc_birth_death.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


if __name__ == "__main__":
    main()
