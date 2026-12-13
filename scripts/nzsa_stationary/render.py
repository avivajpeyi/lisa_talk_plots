"""Render one or more stationary NZSA slides at the reviewed chapter lengths."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

from render_openers import OPENERS, render_opener

ROOT = Path(__file__).resolve().parent
SLIDES = {
    "BinaryToEarth": ("03", 12), "EarthAndLISA": ("05", 14),
    "Channels": ("06", 6), "SpectralMatrix": ("07", 8),
    "CoarseGraining": ("09", 11), "Cholesky": ("10", 7),
    "BeijingBasis": ("11", 10), "SplinePenalty": ("12", 10),
    "BayesianModel": ("13", 8), "SharedPosterior": ("14", 12),
    "LISAResults": ("18", 7),
}
GALLERY = ("BinaryToEarth", "EarthAndLISA", "Channels", "SpectralMatrix", "CoarseGraining", "SplinePenalty", "BayesianModel", "SharedPosterior")
LECTERN = {"CoarseGraining": 9, "BayesianModel": 13, "SharedPosterior": 14}
SEPARATE_INPUTS = {
    "Cholesky": ("cholesky.png", "5e7f3b7942fcee65d767b3463ca6e2f509fd9f3abaf683aa4e03ffe94edd7928"),
    "BeijingBasis": ("beijing-basis.gif", "2e5062a755eb25e286e9eabe040f5241e45e87d338bc33b6ce49dd342831eb42"),
}

def render(output, scenes):
    media = output / "media"
    clips = output / "clips"
    clips.mkdir(parents=True, exist_ok=True)
    for scene in scenes:
        if scene in SEPARATE_INPUTS:
            name, digest = SEPARATE_INPUTS[scene]
            asset = ROOT / "assets" / name
            if not asset.is_file() or hashlib.sha256(asset.read_bytes()).hexdigest() != digest:
                raise SystemExit(f"{scene} requires the original {name}. See README.md for its SHA-256.")
    legacy = [scene for scene in scenes if scene not in LECTERN and scene not in OPENERS]
    if legacy:
        subprocess.run([sys.executable, "-m", "manim", "-qm", "--fps", "24", "--disable_caching",
                        "--media_dir", str(media), str(ROOT / "scenes.py"), *legacy],
                       check=True, cwd=ROOT, env=dict(os.environ, OPENBLAS_NUM_THREADS="1"))
    for scene in scenes:
        if scene in OPENERS:
            number, duration = SLIDES[scene]
            render_opener(scene, media, clips / f"{number}-{scene}.mp4", number, duration)
            continue
        if scene in LECTERN:
            from lectern import artwork, render as reviewed

            number = LECTERN[scene]
            renderer = artwork if number in artwork.NAMES else reviewed
            destination = media / "lectern"
            renderer.export(number, destination)
            stem = destination / renderer.NAMES[number]
            shutil.copyfile(stem.with_suffix(".mp4"), clips / f"{number:02}-{scene}.mp4")
            stills = output / "stills"
            stills.mkdir(exist_ok=True)
            shutil.copyfile(stem.with_suffix(".png"), stills / f"{number:02}-{scene}.png")
            continue
        num, duration = SLIDES[scene]
        source = media / "videos" / "scenes" / "720p24" / f"{scene}.mp4"
        target = clips / f"{num}-{scene}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source),
                        "-vf", "fps=24,tpad=stop_mode=clone:stop_duration=1,setsar=1",
                        "-frames:v", str(duration * 24), "-an", "-c:v", "libx264",
                        "-preset", "fast", "-crf", "17", "-threads", "2", "-g", "48",
                        "-pix_fmt", "yuv420p", "-video_track_timescale", "90000",
                        "-movflags", "+faststart", str(target)], check=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("scenes", nargs="*", help=", ".join(SLIDES))
    args = parser.parse_args()
    for name in args.scenes:
        if name not in SLIDES:
            parser.error(f"Unknown scene: {name}")
    render(args.output.resolve(), args.scenes or GALLERY)
