"""Generate B1, B2 (including progressive reveal files), and B3."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle
from scipy.signal import chirp, spectrogram, windows

from common import BLUE, GRID, INK, LIGHT, MID, ORANGE, PURPLE, WHITE, export_static, set_talk_style
from lisa_covariance import OMS_ASD_REALISTIC, TM_ASD_REALISTIC, xyz_covariance

WDM_ROOT = Path("/Users/avi/Documents/projects/wdm_psd/wdm_psd")
if str(WDM_ROOT) not in sys.path:
    sys.path.insert(0, str(WDM_ROOT))
from tv_pspline_psd.datasets.lisa_tdi import (  # noqa: E402
    LISANoiseConfig,
    true_psd_lisa,
)


def _draw_noise(psd: np.ndarray, n: int, dt: float, rng: np.random.Generator) -> np.ndarray:
    spectrum = np.zeros(n // 2 + 1, dtype=complex)
    scale = np.sqrt(n / (4.0 * dt) * np.maximum(psd, np.finfo(float).tiny))
    z = rng.standard_normal(n // 2 - 1) + 1j * rng.standard_normal(n // 2 - 1)
    spectrum[1:-1] = scale[1:-1] * z
    spectrum[-1] = np.sqrt(n / (2.0 * dt) * psd[-1]) * rng.standard_normal()
    return np.fft.irfft(spectrum, n=n)


def _whiten(x: np.ndarray, psd: np.ndarray, dt: float) -> np.ndarray:
    transfer = np.sqrt(np.maximum(psd, np.finfo(float).tiny) / (2.0 * dt))
    return np.fft.irfft(np.fft.rfft(x) / transfer, n=x.size)


def _colour(x_white: np.ndarray, psd: np.ndarray, dt: float) -> np.ndarray:
    """Inverse of ``_whiten`` for a deterministic injection."""
    transfer = np.sqrt(np.maximum(psd, np.finfo(float).tiny) / (2.0 * dt))
    return np.fft.irfft(np.fft.rfft(x_white) * transfer, n=x_white.size)


def _spectrogram_db(x: np.ndarray, dt: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    freq, time, power = spectrogram(
        x,
        fs=1.0 / dt,
        window=("tukey", 0.25),
        # Finer frequency bins remove the artificial staircase from the first
        # version; heavy overlap retains smooth time evolution.
        nperseg=8192,
        noverlap=7936,
        detrend=False,
        scaling="spectrum",
        mode="psd",
    )
    return time / 3600.0, freq, 10.0 * np.log10(np.maximum(power, np.finfo(float).tiny))


def make_b1() -> None:
    """Compare whitening with realised and wrong-epoch instrument PSDs.

    This is a controlled instrument-only example.  The realised epoch has a
    four-times-higher test-mass ASD than the nominal ``noise5a`` epoch; the OMS
    levels and all transfer functions are unchanged.  Both PSDs are recomputed
    from the analytic per-MOSA covariance.  There is no Galactic foreground.
    """
    rng = np.random.default_rng(20260825)
    dt = 2.0
    n = 2**17
    time = np.arange(n) * dt
    freq = np.fft.rfftfreq(n, dt)
    eval_freq = freq.copy()
    eval_freq[0] = freq[1]
    nominal_psd = xyz_covariance(
        eval_freq, TM_ASD_REALISTIC, OMS_ASD_REALISTIC
    )[:, 0, 0].real
    realised_psd = xyz_covariance(
        eval_freq, 4.0 * TM_ASD_REALISTIC, OMS_ASD_REALISTIC
    )[:, 0, 0].real

    noise = _draw_noise(realised_psd, n, dt, rng)
    duration = time[-1]
    phase_chirp = chirp(time, f0=8.0e-4, f1=8.0e-3, t1=duration, method="linear")
    envelope = windows.tukey(n, alpha=0.10) * (0.75 + 0.25 * (time / duration))
    target_whitened_signal = 1.9 * envelope * phase_chirp
    signal = _colour(target_whitened_signal, realised_psd, dt)
    data = noise + signal
    correct = _whiten(data, realised_psd, dt)
    wrong = _whiten(data, nominal_psd, dt)

    t_cor, f_cor, p_cor = _spectrogram_db(correct, dt)
    t_bad, f_bad, p_bad = _spectrogram_db(wrong, dt)
    band_cor = (f_cor >= 5.0e-4) & (f_cor <= 1.2e-2)
    band_bad = (f_bad >= 5.0e-4) & (f_bad <= 1.2e-2)

    # One shared scale, referenced to the correctly whitened flat-noise level.
    # This makes the colorbar directly comparable between panels.
    white_mid = np.nanmedian(p_cor[band_cor])
    p_cor = p_cor - white_mid
    p_bad = p_bad - white_mid

    cmap = LinearSegmentedColormap.from_list(
        "talk_power", ["#F5F6F7", "#B9CBD9", BLUE, "#253A50", ORANGE]
    )
    fig, axes = plt.subplots(2, 1, figsize=(9.4, 5.4), sharex=True, constrained_layout=True)
    panels = [
        (
            t_cor,
            f_cor[band_cor],
            p_cor[band_cor],
            "correct PSD",
            BLUE,
        ),
        (
            t_bad,
            f_bad[band_bad],
            p_bad[band_bad],
            "wrong PSD",
            ORANGE,
        ),
    ]
    mesh = None
    for ax, (tt, ff, pp, label, label_color) in zip(axes, panels, strict=True):
        mesh = ax.pcolormesh(
            tt,
            ff * 1e3,
            pp,
            shading="auto",
            cmap=cmap,
            vmin=-8.0,
            vmax=14.0,
            rasterized=True,
        )
        ax.set_ylabel("frequency [mHz]")
        ax.set_title(label, loc="left", pad=7, fontsize=19, fontweight="bold", color=label_color)
        ax.spines[["top", "right"]].set_visible(False)
    axes[-1].set_xlabel("time [hours]")
    assert mesh is not None
    colorbar = fig.colorbar(mesh, ax=axes, pad=0.015, fraction=0.035)
    colorbar.set_label("Spectral Power")
    export_static(fig, "B1_whitening")
    plt.close(fig)


def _triangle_links(ax: plt.Axes, x0: float, width: float) -> dict[int, tuple[float, float]]:
    points = {
        1: (x0 + 0.50 * width, 0.80),
        2: (x0 + 0.12 * width, 0.25),
        3: (x0 + 0.88 * width, 0.25),
    }
    for a, b in ((1, 2), (2, 3), (3, 1)):
        p, q = points[a], points[b]
        ax.plot([p[0], q[0]], [p[1], q[1]], color=GRID, lw=7, solid_capstyle="round", zorder=0)
        for start, end in ((p, q), (q, p)):
            vec = np.asarray(end) - np.asarray(start)
            s = np.asarray(start) + 0.18 * vec
            e = np.asarray(start) + 0.82 * vec
            ax.add_patch(
                FancyArrowPatch(
                    s,
                    e,
                    arrowstyle="-|>",
                    mutation_scale=13,
                    lw=2.4,
                    color=BLUE,
                    shrinkA=0,
                    shrinkB=0,
                )
            )
    for number, (x, y) in points.items():
        ax.add_patch(Circle((x, y), 0.038, facecolor=WHITE, edgecolor=INK, lw=2.0, zorder=3))
        ax.text(x, y, str(number), ha="center", va="center", fontsize=18, fontweight="bold")
    arm_labels = [
        ("arm 12", (x0 + 0.25 * width, 0.55), 55),
        ("arm 23", (x0 + 0.50 * width, 0.17), 0),
        ("arm 31", (x0 + 0.75 * width, 0.55), -55),
    ]
    for text, (x, y), rotation in arm_labels:
        ax.text(x, y, text, ha="center", va="center", fontsize=17, rotation=rotation, color=MID)
    return points


def _channel_boxes(ax: plt.Axes, x0: float, width: float, links: dict[int, tuple[float, float]]) -> None:
    box_x = x0 + 0.45 * width
    ys = [0.70, 0.50, 0.30]
    for label, y in zip("XYZ", ys, strict=True):
        ax.add_patch(
            FancyBboxPatch(
                (box_x, y - 0.065),
                0.30 * width,
                0.13,
                boxstyle="round,pad=0.012,rounding_size=0.02",
                facecolor=WHITE,
                edgecolor=INK,
                lw=1.8,
            )
        )
        ax.text(box_x + 0.15 * width, y, label, ha="center", va="center", fontsize=23, fontweight="bold")
    # Each box receives faint traces from multiple arms; exact TDI algebra is
    # intentionally not encoded.
    source_x = x0 + 0.04 * width
    source_ys = [0.72, 0.50, 0.28]
    for sy in source_ys:
        for y in ys:
            ax.plot(
                [source_x, box_x],
                [sy, y],
                color=BLUE,
                alpha=0.16,
                lw=1.4,
                solid_capstyle="round",
                zorder=-1,
            )
    for sy in source_ys:
        ax.plot([source_x - 0.03 * width, source_x + 0.03 * width], [sy, sy], color=BLUE, lw=5)


def _matrix_grid(ax: plt.Axes, x0: float, width: float) -> None:
    labels = [["SXX", "SXY", "SXZ"], ["SYX", "SYY", "SYZ"], ["SZX", "SZY", "SZZ"]]
    cell = min(width / 3.3, 0.165)
    left = x0 + (width - 3 * cell) / 2
    bottom = 0.30
    for i in range(3):
        for j in range(3):
            diagonal = i == j
            ax.add_patch(
                Rectangle(
                    (left + j * cell, bottom + (2 - i) * cell),
                    cell,
                    cell,
                    facecolor=ORANGE if diagonal else BLUE,
                    edgecolor=WHITE,
                    lw=3,
                    alpha=0.92 if diagonal else 0.78,
                )
            )
            a, b, c = labels[i][j]
            ax.text(
                left + (j + 0.5) * cell,
                bottom + (2.5 - i) * cell,
                rf"$S_{{{b}{c}}}$",
                ha="center",
                va="center",
                fontsize=19,
                color=WHITE,
                fontweight="bold",
            )


def make_b2() -> None:
    for reveal in (1, 2, 3):
        fig, ax = plt.subplots(figsize=(10.8, 5.9), constrained_layout=True)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        _triangle_links(ax, 0.02, 0.27)
        if reveal >= 2:
            ax.add_patch(FancyArrowPatch((0.31, 0.50), (0.39, 0.50), arrowstyle="-|>", mutation_scale=18, lw=2, color=MID))
            _channel_boxes(ax, 0.36, 0.26, {})
        if reveal >= 3:
            ax.add_patch(FancyArrowPatch((0.65, 0.50), (0.72, 0.50), arrowstyle="-|>", mutation_scale=18, lw=2, color=MID))
            _matrix_grid(ax, 0.71, 0.27)
            ax.text(
                0.84,
                0.12,
                "shared arms mean shared noise — the target is a matrix at every frequency, not a curve",
                ha="center",
                va="center",
                fontsize=18,
                color=INK,
                wrap=True,
            )
        export_static(fig, f"B2_stage{reveal}")
        if reveal == 3:
            export_static(fig, "B2_links_to_matrix")
        plt.close(fig)


def make_b3() -> None:
    config = LISANoiseConfig(
        tobs_key="1yr",
        modulation_model="digman_cornish",
        dc_channel="A",
        dc_tobs_key="1yr",
        n_year_cycles=1.0,
        normalize=False,
    )
    days = np.linspace(0.0, 365.25, 366)
    u = days / 365.25
    freq = np.geomspace(1.0e-4, 1.2e-2, 220)
    surface = true_psd_lisa(u, freq, config, norm_ref=1.0)
    gap = (days >= 212.0) & (days < 219.0)
    shown = np.log10(surface)
    shown[gap, :] = np.nan

    cmap = LinearSegmentedColormap.from_list(
        "surface", ["#F4F6F7", "#B9CBD9", BLUE, "#283C50", ORANGE]
    )
    cmap.set_bad("#D7DADF")
    fig, ax = plt.subplots(figsize=(9.2, 5.0), constrained_layout=True)
    mesh = ax.pcolormesh(days, freq * 1e3, shown.T, shading="auto", cmap=cmap)
    ax.set_yscale("log")
    ax.set_xlabel("mission time [days]")
    ax.set_ylabel("frequency [mHz]")
    ax.text(
        0.98,
        0.95,
        "analytic simulation",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=14,
        color=INK,
        bbox={"facecolor": WHITE, "edgecolor": "none", "alpha": 0.86, "pad": 4},
    )
    colorbar = fig.colorbar(mesh, ax=ax, pad=0.02, aspect=25)
    colorbar.set_label(r"$\log_{10} S(t,f)$")
    ax.spines[["top", "right"]].set_visible(False)
    export_static(fig, "B3_time_frequency_gap")
    plt.close(fig)


def main() -> None:
    set_talk_style()
    make_b2()
    make_b1()
    make_b3()


if __name__ == "__main__":
    main()
