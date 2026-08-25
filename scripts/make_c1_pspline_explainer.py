"""Minimal Manim animation of a weighted B-spline expansion.

The target is constructed from the displayed basis, so this is an explanatory
representation/recovery animation rather than a statistical fit to data.

The basis functions are *standard cardinal cubic B-splines*. Their natural
maximum is 2/3; they are deliberately not rescaled to unit peak.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from manim import (
    DashedVMobject,
    Dot,
    Line,
    Scene,
    SVGMobject,
    Text,
    ValueTracker,
    VGroup,
    VMobject,
    WHITE,
    always_redraw,
    config,
    smooth,
)


ROOT = Path(__file__).resolve().parents[1]

COLORS = [
    "#007FAF",
    "#FF6B00",
    "#DFA900",
    "#8F2DA6",
    "#4E9A06",
    "#159FBE",
    "#C8102E",
]
INK = "#20252B"
TARGET_GREY = "#7A7A7A"
TRACK = "#C7C7C7"

config.background_color = WHITE
config.frame_rate = 30


def cardinal_cubic(u: np.ndarray) -> np.ndarray:
    """Standard centred cardinal cubic B-spline, with B(0) = 2/3."""
    a = np.abs(np.asarray(u, dtype=float))
    result = np.zeros_like(a)
    inner = a < 1.0
    shoulder = (a >= 1.0) & (a < 2.0)
    result[inner] = (4.0 - 6.0 * a[inner] ** 2 + 3.0 * a[inner] ** 3) / 6.0
    result[shoulder] = (2.0 - a[shoulder]) ** 3 / 6.0
    return result


def polyline(points: np.ndarray, color: str, width: float) -> VMobject:
    curve = VMobject(color=color, stroke_width=width)
    curve.set_points_as_corners(points)
    return curve


class PSplineExplainer(Scene):
    """Show colour-matched weights adjusting a basis expansion to a target."""

    def construct(self) -> None:
        n_basis = 7
        frequency = np.linspace(0.0, 10.0, 601)
        # With centres 2,...,8 and unit spacing, every displayed basis has its
        # complete support inside the frame: [centre-2, centre+2].
        centres = np.linspace(2.0, 8.0, n_basis)
        spacing = centres[1] - centres[0]
        basis = np.array(
            [cardinal_cubic((frequency - centre) / spacing) for centre in centres]
        )

        # The dashed target is exactly in the span of the displayed basis.
        initial_weights = np.full(n_basis, 0.42)
        target_weights = np.array([0.34, 0.70, 1.08, 0.76, 1.24, 0.72, 0.38])
        target_curve = target_weights @ basis

        left, right = -6.35, 6.35
        baseline = -0.15
        curve_scale = 2.45

        def to_scene(values: np.ndarray) -> np.ndarray:
            x_coord = left + (frequency / 10.0) * (right - left)
            y_coord = baseline + curve_scale * values
            return np.column_stack([x_coord, y_coord, np.zeros_like(x_coord)])

        equation = SVGMobject(ROOT / "C1_pspline_equation.svg")
        equation.set_color(INK)
        equation.set(width=3.8)
        equation.move_to([-3.72, 3.18, 0.0])

        weight_trackers = [ValueTracker(value) for value in initial_weights]

        def current_weights() -> np.ndarray:
            return np.array([tracker.get_value() for tracker in weight_trackers])

        contributions = VGroup()
        for index in range(n_basis):
            contributions.add(
                always_redraw(
                    lambda i=index: polyline(
                        to_scene(current_weights()[i] * basis[i]),
                        COLORS[i],
                        width=6.5,
                    )
                )
            )

        reconstruction = always_redraw(
            lambda: polyline(
                to_scene(current_weights() @ basis),
                INK,
                width=8.5,
            )
        )
        target = DashedVMobject(
            polyline(to_scene(target_curve), TARGET_GREY, width=5.0),
            num_dashes=70,
            dashed_ratio=0.55,
        )
        target.set_opacity(0.72)
        target_label = Text(
            "target",
            color=TARGET_GREY,
            font="Arial",
            font_size=22,
        ).move_to([5.48, 2.18, 0.0])

        # Matching slider colours link each weight to its basis contribution.
        slider_bottom = -3.38
        slider_top = -2.18
        slider_height = slider_top - slider_bottom
        maximum_weight = 1.30
        slider_x = left + (centres / 10.0) * (right - left)

        tracks = VGroup(
            *[
                Line(
                    [x_position, slider_bottom, 0.0],
                    [x_position, slider_top, 0.0],
                    color=TRACK,
                    stroke_width=3.0,
                )
                for x_position in slider_x
            ]
        )
        knobs = VGroup()
        for index in range(n_basis):
            knobs.add(
                always_redraw(
                    lambda i=index: Dot(
                        [
                            slider_x[i],
                            slider_bottom
                            + slider_height * current_weights()[i] / maximum_weight,
                            0.0,
                        ],
                        radius=0.105,
                        color=COLORS[i],
                    )
                )
            )

        weight_labels = VGroup(
            *[
                Text(
                    f"w{index + 1}",
                    color=COLORS[index],
                    font="Arial",
                    font_size=19,
                ).move_to([slider_x[index], slider_bottom - 0.28, 0.0])
                for index in range(n_basis)
            ]
        )

        # Begin on the complete fitting view.  The matching hold at the end
        # makes the exported movie return cleanly to this exact state.
        self.add(
            equation,
            contributions,
            reconstruction,
            target,
            target_label,
            tracks,
            knobs,
            weight_labels,
        )
        self.wait(0.60)

        # Fit left-to-right, hold the recovered target, then undo the same
        # adjustments right-to-left.  The last frame equals the first frame.
        for tracker, target_value in zip(weight_trackers, target_weights):
            self.play(
                tracker.animate.set_value(float(target_value)),
                run_time=0.45,
                rate_func=smooth,
            )
        self.wait(0.75)
        for tracker, initial_value in zip(
            reversed(weight_trackers), reversed(initial_weights)
        ):
            self.play(
                tracker.animate.set_value(float(initial_value)),
                run_time=0.45,
                rate_func=smooth,
            )
        self.wait(0.60)


if __name__ == "__main__":
    raise SystemExit(
        "Render with Manim: manim -qh make_c1_pspline_explainer.py PSplineExplainer"
    )
