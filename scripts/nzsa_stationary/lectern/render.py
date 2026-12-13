from pathlib import Path
import argparse,subprocess
from .graphics import FPS
from .artwork import export as export_checkpoint
NAMES={14:"NZSA - 14 - VI warm-starts NUTS",15:"NZSA - 15 - LISA matrix posterior",17:"NZSA - 17 - Comparing noise models",18:"NZSA - 18 - Coherence over time spans",19:"NZSA - 19 - Joint signal and noise"}
SECONDS={14:12,15:8,17:7,18:7,19:7}
def frame(n,t):
    if n==14:
        from .sampling import frame as make
    else:
        from .results import frame as result_frame
        return result_frame(n,t)
    return make(t)

def export(n,dest):
    dest.mkdir(exist_ok=True,parents=True)
    out=dest/NAMES[n]
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720",
         "-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","fast","-crf","17",
         "-threads","2","-g","48","-pix_fmt","yuv420p","-video_track_timescale","90000",
         "-movflags","+faststart",str(out.with_suffix(".mp4"))]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for index in range(FPS*SECONDS[n]):
            encoder.stdin.write(frame(n,index/FPS).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg failed")
    frame(n,SECONDS[n]).save(out.with_suffix(".png"))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument('slide',type=int,choices=(9,13,14,15,17,18,19))
    p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.slide in (9,13): export_checkpoint(a.slide,a.output)
    else: export(a.slide,a.output)

