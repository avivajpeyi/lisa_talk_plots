"""Mechanical delivery checks for formats, dimensions, frame rates, and scope."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image

from common import ROOT


STATIC_STEMS = [
    "B1_whitening",
    "B2_links_to_matrix",
    "B2_stage1",
    "B2_stage2",
    "B2_stage3",
    "B3_time_frequency_gap",
    "B4_aet_validity",
]
ANIMATIONS = {
    "A1_orbit": 15.0,
    "A2_asymmetry": 12.0,
    "A3_orbit_coherence": 15.0,
    "A4_symmetry_breaking": 16.0,
    "E1_rjmcmc_birth_death": 14.0,
}


def _probe(path: Path) -> dict:
    output = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(path),
        ],
        text=True,
    )
    return json.loads(output)


def main() -> None:
    failures: list[str] = []
    for stem in STATIC_STEMS:
        for suffix in (".pdf", ".png"):
            path = ROOT / f"{stem}{suffix}"
            if not path.exists() or path.stat().st_size == 0:
                failures.append(f"missing or empty: {path.name}")
        png = ROOT / f"{stem}.png"
        if png.exists():
            with Image.open(png) as image:
                if image.width < 1800 or image.height < 900:
                    failures.append(f"static PNG too small: {png.name} = {image.size}")

    for stem, expected_duration in ANIMATIONS.items():
        for suffix in (".mp4", ".gif", ".png"):
            path = ROOT / f"{stem}{suffix}"
            if not path.exists() or path.stat().st_size == 0:
                failures.append(f"missing or empty: {path.name}")
        mp4 = ROOT / f"{stem}.mp4"
        if mp4.exists():
            metadata = _probe(mp4)
            video = next((stream for stream in metadata["streams"] if stream["codec_type"] == "video"), None)
            audio = [stream for stream in metadata["streams"] if stream["codec_type"] == "audio"]
            if video is None:
                failures.append(f"no video stream: {mp4.name}")
            else:
                if video.get("codec_name") != "h264":
                    failures.append(f"not H.264: {mp4.name}")
                if video.get("r_frame_rate") != "25/1":
                    failures.append(f"not 25 fps: {mp4.name}")
            if audio:
                failures.append(f"audio stream present: {mp4.name}")
            duration = float(metadata["format"]["duration"])
            if abs(duration - expected_duration) > 0.05:
                failures.append(f"wrong duration: {mp4.name} = {duration:.3f}s")

        gif = ROOT / f"{stem}.gif"
        if gif.exists():
            with Image.open(gif) as image:
                if not getattr(image, "is_animated", False):
                    failures.append(f"GIF not animated: {gif.name}")
                if image.info.get("loop") != 0:
                    failures.append(f"GIF not set to loop forever: {gif.name}")

    # Guard the superseded non-stationary metrics from the visible B3 PDF.
    b3_pdf = ROOT / "B3_time_frequency_gap.pdf"
    if b3_pdf.exists():
        text = subprocess.check_output(["pdftotext", str(b3_pdf), "-"], text=True).lower()
        forbidden = ("rmse", "coverage", "log-score", "log score", "buffer")
        for word in forbidden:
            if word in text:
                failures.append(f"forbidden quantitative B3 text: {word}")

    if failures:
        raise SystemExit("QA failed:\n- " + "\n- ".join(failures))
    print("QA passed: all required assets, formats, dimensions, animation metadata, and B3 scope checks.")


if __name__ == "__main__":
    main()
