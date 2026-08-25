"""Encoding helpers shared by A1 and A2."""

from __future__ import annotations

import subprocess
from pathlib import Path

import matplotlib.animation as animation


def save_h264_and_gif(
    anim: animation.FuncAnimation,
    mp4: Path,
    gif: Path,
    *,
    fps: int = 25,
    gif_width: int = 1000,
) -> None:
    """Write H.264 once, then derive a looping palette-optimised GIF."""
    writer = animation.FFMpegWriter(
        fps=fps,
        codec="libx264",
        extra_args=["-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", "-an"],
    )
    anim.save(mp4, writer=writer, dpi=100)
    filter_graph = (
        f"fps={fps},scale={gif_width}:-1:flags=lanczos,split[s0][s1];"
        "[s0]palettegen=max_colors=192:stats_mode=diff[p];"
        "[s1][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(mp4),
            "-filter_complex",
            filter_graph,
            "-loop",
            "0",
            str(gif),
        ],
        check=True,
    )

