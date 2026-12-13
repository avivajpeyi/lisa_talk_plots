"""Editable, full-slide artwork for the stationary NZSA presentation."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import argparse
import subprocess

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.mathtext import math_to_image

SIZE = (1280, 720)
FPS = 24
SECONDS = {9: 11, 13: 8}
NAMES = {9: "NZSA - 09 - Coarse frequency bins", 13: "NZSA - 13 - Cholesky likelihood"}
INK, MUTED, BLUE, TEAL = "#132338", "#456078", "#2E63A1", "#007A6F"
WHITE, LINE = "#FFFFFF", "#D9E5ED"
# Six adjacent coarse bins, each pooling six fine-frequency estimates.
# Three synthetic block periodograms are averaged on their common fine grid.
powers = np.array([4,6,3,5,2,4, 5,3,6,4,8,5, 4,7,6,8,5,7,
                   8,6,9,7,5,8, 6,4,7,3,6,5, 4,6,3,5,2,4],dtype=float)
delta = np.resize(np.array([.8,-1.2,.6,-.9,1.1,-.4]),powers.shape)
BLOCKS = np.stack([powers-delta, powers+2*delta, powers-delta])
FINE = BLOCKS.mean(axis=0)
EDGE = np.linspace(112,1154,7)
X = np.linspace(112,1154,73)[1::2]
Y = 485 - 23 * FINE
GROUPS = tuple(slice(6*j,6*j+6) for j in range(6))

def ease(t, start, length):
    u = np.clip((t-start)/length, 0, 1)
    return u*u*(3-2*u)

def mix(a,b,u):
    a,b = np.array(ImageColor.getrgb(a)),np.array(ImageColor.getrgb(b))
    return tuple(np.rint(a+(b-a)*u).astype(int))

@lru_cache
def font(size,bold=False):
    prop = FontProperties(family="Liberation Sans",weight="bold" if bold else "normal")
    return ImageFont.truetype(findfont(prop),size)

def label(im,x,y,s,size,color=INK,bold=False,anchor="lt"):
    ImageDraw.Draw(im).text((x,y),s,font=font(size,bold),fill=color,anchor=anchor)

def page(title,n):
    im=Image.new("RGB",SIZE,WHITE)
    label(im,72,49,title,46,bold=True)
    label(im,1253,698,f"{n:02d}",20,MUTED,True,"rb")
    return im

def circle(draw,x,y,r,color,outline=None,width=1):
    draw.ellipse((x-r,y-r,x+r,y+r),fill=color,outline=outline,width=width)

@lru_cache
def graph_base():
    im=page("Coarse-graining the periodogram",9)
    label(im,73,120,"One power component of the periodogram matrix",27,MUTED)
    label(im,73,676,"Vajpeyi et al. (2026), Fig. 1",18,MUTED)
    return im

def graph(t):
    im=graph_base().copy()
    d=ImageDraw.Draw(im)
    first = ease(t,1.35,.5)
    # The upper legend stays visible so the faint, stationary input locations
    # and filled coarse means can be read together when the motion has stopped.
    circle(d,125,211,8,WHITE,BLUE,3)
    label(im,146,211,"Block-averaged periodograms",28,INK,False,"lm")
    if first:
        circle(d,693,211,12,mix(WHITE,TEAL,first))
        label(im,717,211,"One value per coarse bin",29,mix(WHITE,INK,first),True,"lm")
    for j,(g,start) in enumerate(zip(GROUPS,(1.15,2.9,4.55,6.25,6.25,6.25))):
        col=(TEAL,BLUE)[j%2]
        fill=("#E8F5F1","#ECF2FA")[j%2]
        highlight=ease(t,start,.48)
        u=ease(t,start+.40,1.27)
        left,right=EDGE[j:j+2]
        if highlight:
            d.rectangle((left,255,right,518),fill=mix(WHITE,fill,highlight))
            for edge in (left,right):
                d.line((edge,255,edge,519),fill=mix(WHITE,col,.72*highlight),width=3)
            d.line((left,255,right,255),fill=mix(WHITE,col,.60*highlight),width=2)
        cx,cy=X[g].mean(),Y[g].mean()
        for x,y in zip(X[g],Y[g]):
            # Outline stays at the input position, while every solid dot moves.
            circle(d,x,y,6,WHITE,mix(BLUE,"#9DACBA",u),2)
            if highlight and u < 1:
                circle(d,x+(cx-x)*u,y+(cy-y)*u,6+3*u,mix(WHITE,col,highlight),col,2)
        if u >= 1:
            circle(d,cx,cy,13,col,WHITE,2)
    # One stationary frequency axis spans all six coarse bands for the entire slide.
    d.line((94,519,1178,519),fill=INK,width=5)
    d.polygon(((1172,510),(1190,519),(1172,528)),fill=INK)
    for x in X:
        d.line((x,519,x,526),fill=INK,width=2)
    for x in EDGE:
        d.line((x,519,x,534),fill=INK,width=4)
    label(im,635,554,"Frequency",37,INK,True,"mt")
    return im

@lru_cache
def math_image(expr,height,maxwidth):
    buf=BytesIO()
    math_to_image("$"+expr+"$",buf,prop=FontProperties(size=34),dpi=180,format="png",color=INK)
    buf.seek(0)
    im=Image.open(buf).convert("RGB")
    factor=min(height/im.height,maxwidth/im.width)
    return im.resize((round(im.width*factor),round(im.height*factor)),Image.Resampling.LANCZOS)

def formula(im,x,mid,expr,height,maxwidth):
    art=math_image(expr,height,maxwidth)
    im.paste(art,(x,round(mid-art.height/2)))

@lru_cache
def model(factored):
    im=page("The Bayesian model",13)
    x=280
    label(im,72,136,"Core Whittle",29,BLUE,True)
    label(im,72,173,"likelihood",29,BLUE,True)
    determinant="D_h" if factored else "S_h"
    precision=r"T_h^{*}D_h^{-1}T_h" if factored else r"S_h^{-1}"
    expr=(r"\log \mathcal{L}=-\sum_h m_h\left[\log\det "+determinant
          +r"+\mathrm{tr}\!\left("+precision+r"Y_h\right)\right]+C")
    formula(im,x,165,expr,82,925)
    formula(im,x,236,r"Y_h",28,55)
    label(im,x+66,236,"Mean periodogram matrix divided by the time block duration",25,MUTED,anchor="lm")
    formula(im,x,273,r"m_h",25,55)
    label(im,x+66,273,"Number of periodograms pooled in bin h",25,MUTED,anchor="lm")
    d=ImageDraw.Draw(im)
    d.line((72,309,1208,309),fill=LINE,width=2)
    label(im,72,344,"Spline prior",30,TEAL,True)
    formula(im,x,362,r"\mathbf{w}_j\mid\phi_j\sim\mathcal{N}\!\left(0,(\phi_j\widetilde{P}_j)^{-1}\right)",55,850)
    # The arrow tip sits immediately below the conditioning phi_j.
    d.line((441,425,389,395),fill=TEAL,width=3)
    d.polygon([(386,392),(392,405),(400,395)],fill=TEAL)
    label(im,451,428,"Hierarchical prior on smoothness (details omitted)",25,TEAL,anchor="lm")
    d.line((72,479,1208,479),fill=LINE,width=2)
    label(im,72,523,"Posterior",30,INK,True)
    formula(im,x,553,r"p(w,\phi\mid Y)\propto\mathcal{L}(Y\mid S(w))\,p(w\mid\phi)\,p(\phi)",55,926)
    return im

def artwork(n,t):
    if n==9:
        return graph(t)
    # Brief dissolve through white only on the likelihood line.
    if t <= 1.8:
        return model(False)
    if t >= 2.16:
        return model(True)
    im=model(t>=1.98).copy()
    box=(274,110,1212,215)
    field=im.crop(box)
    white=Image.new("RGB",field.size,WHITE)
    im.paste(Image.blend(field,white,1-abs(t-1.98)/.18),box[:2])
    return im

def export(n,dest):
    dest.mkdir(exist_ok=True,parents=True)
    out=dest/NAMES[n]
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720",
         "-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","fast","-crf","17",
         "-threads","2","-g","48","-pix_fmt","yuv420p","-video_track_timescale","90000",
         "-movflags","+faststart",str(out.with_suffix(".mp4"))]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for frame in range(FPS*SECONDS[n]):
            encoder.stdin.write(artwork(n,frame/FPS).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg failed")
    artwork(n,SECONDS[n]).save(out.with_suffix(".png"))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("dest",type=Path)
    parser.add_argument("--slide",type=int,choices=(9,13))
    args=parser.parse_args()
    for slide in ([args.slide] if args.slide else SECONDS):
        export(slide,args.dest)


