"""Rebuild the opening animations from the original Manim scene geometry."""
from pathlib import Path
import subprocess
import sys

OPENERS = {
    "BinaryToEarth": ("gw_earth_strain", ("BinaryToEarth",)),
    "EarthAndLISA": ("orbit_clean", ("OrbitAndScale", "StretchAndSqueeze")),
}


def render_opener(scene, media, target, number, duration):
    module, classes = OPENERS[scene]
    source = Path(__file__).with_name(module + ".py")
    subprocess.run([sys.executable, "-m", "manim", "-qm", "--fps", "24",
                    "--disable_caching", "--media_dir", str(media), str(source), *classes],
                   check=True)
    folder = media / "videos" / module / "720p24"
    listing = folder / "order.txt"
    listing.write_text("".join(f"file '{name}.mp4'\n" for name in classes))
    style = "font='Liberation Sans\\:style=Bold':fontcolor=#456078:fontsize=20:x=w-tw-27:y=h-th-20"
    filters = f"fps=24,setsar=1,tpad=stop_mode=clone:stop_duration={duration},drawtext=text={number}:{style}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(listing), "-vf", filters, "-t", str(duration), "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-threads", "1",
                    "-pix_fmt", "yuv420p", "-g", "48", "-movflags", "+faststart", str(target)],
                   check=True)

