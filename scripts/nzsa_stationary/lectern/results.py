"""Projected layouts for the paper's asymmetric H2 result and likelihood extension."""
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw
from .graphics import page,label,ease,BLUE,TEAL,INK,MUTED,WHITE,LINE
from .artwork import formula, math_image

PLOTS=Path(__file__).parent/"plots"
# Fig. 3b horizontal gridline positions in native axes coordinates,
# ordered bottom to top. Only display the three major power labels.
YT={"XX":(.2092,.4863,.7634),"YY":(.2053,.4817,.7580),"ZZ":(.2096,.4851,.7606)}
FREQ=[-4,-3,-2,-1]
@lru_cache
def plate(key,mode,w,h):
    return Image.open(PLOTS/f"{mode}-{key}.png").convert("RGBA").resize((w,h),Image.Resampling.LANCZOS)

def plot(im,key,mode,x,y,w,h,ticks=21,xlabels=True):
    d=ImageDraw.Draw(im)
    ys=YT.get(key,(.00990,.5050,1))
    labs=(-14,-12,-10) if key in YT else ("0","0.5","1")
    for frac,lab in zip(ys,labs):
        yy=y+h-round(h*frac)
        d.line((x,yy,x+w,yy),fill="#E2E9EE",width=1)
        if key in YT:
            a=math_image(r"10^{"+str(lab)+"}",ticks,56)
            im.paste(a,(x-8-a.width,round(yy-a.height/2)))
        else: label(im,x-7,yy,lab,ticks,MUTED,anchor="rm")
    for j,lab in enumerate(FREQ):
        xx=x+round(j*w/3)
        d.line((xx,y,xx,y+h),fill="#E7EDF2",width=1)
        if xlabels:
            a=math_image(r"10^{"+str(lab)+"}",ticks,48)
            im.paste(a,(round(xx-a.width/2),y+h+8))
    a=plate(key,mode,w,h);im.paste(a,(x,y),a)
    d.line((x,y,x,y+h,x+w,y+h),fill=INK,width=2)

def ref(im,s):
    label(im,73,680,s,18,MUTED)
@lru_cache
def overview(complete):
    im=page("LISA spectral matrix",15)
    label(im,73,116,"One month of asymmetric noise  ·  Unrestricted XYZ fit",29,MUTED)
    for row,keys in enumerate([["XX","YY","ZZ"],["YX","ZX","ZY"]]):
        if row and not complete: continue
        y=(225,443)[row]
        label(im,73,y+35,("Power","Coherence")[row],28,INK,True)
        label(im,73,y+78,("PSD (1/Hz)","Magnitude")[row],22,MUTED)
        for j,key in enumerate(keys):
            x=270+320*j; w=250
            expr=(r"S_{"+key+"}") if row==0 else (r"|C_{"+key+"}|")
            a=math_image(expr,27,85)
            im.paste(a,(round(x+(w-a.width)/2),y-14-a.height))
            plot(im,key,"month",x,y,w,126,18,row==1)
    label(im,715,611,"Frequency (Hz)",25,INK,True,"mt")
    d=ImageDraw.Draw(im)
    d.rectangle((74,643,104,655),fill="#AACAE2")
    label(im,116,649,"90% credible band",21,MUTED,anchor="lm")
    d.line((349,649,380,649),fill="#AAA",width=3)
    label(im,391,649,"Welch reference",21,MUTED,anchor="lm")
    label(im,849,649,"Coherence omits phase.",22,MUTED,anchor="lm")
    ref(im,"Vajpeyi et al. (2026), Fig. 3b")
    return im

@lru_cache
def compare(complete):
    im=page("Diagonal vs full fit",17)
    label(im,73,121,"One month of simulated LISA data",29,MUTED)
    label(im,74,219,"Noise",28,MUTED,True)
    label(im,651,232,"Diagonal AET",29,INK,True,"mm")
    label(im,1000,232,"Unrestricted XYZ",29,TEAL,True,"mm")
    d=ImageDraw.Draw(im)
    d.line((72,267,1206,267),fill=LINE,width=2)
    for row,items in enumerate([("Symmetric","0.0043","0.0047"),("Asymmetric","0.033","0.0011")]):
        if row and not complete:continue
        y=326+126*row
        if row: d.rounded_rectangle((72,y-45,1206,y+46),radius=10,fill="#EBF5F2")
        label(im,96,y,items[0],33,INK,True,"lm")
        label(im,651,y,items[1],38,INK,False,"mm")
        label(im,1000,y,items[2],38,TEAL,True,"mm")
    label(im,74,568,"Relative integrated squared error of the XYZ matrix. Lower is better.",29,MUTED)
    ref(im,"Vajpeyi et al. (2026), Table 2")
    return im

@lru_cache
def zoom(complete):
    im=page("X–Y coherence at one month and one year",18)
    label(im,73,119,"Asymmetric noise  ·  Magnitude of the fitted X–Y coherence",28,MUTED)
    for j,(mode,heading) in enumerate([("monthonly","One month"),("year","One year")]):
        if j and not complete:continue
        x=146+604*j
        label(im,x+202,197,heading,30,BLUE if j==0 else TEAL,True,"mt")
        plot(im,"YX",mode,x,268,408,225,23)
        label(im,x+206,546,"Frequency (Hz)",25,INK,anchor="mt")
    label(im,72,613,"Below 0.01 Hz, the longer observation tightens the 90% band.",29,INK)
    ref(im,"Vajpeyi et al. (2026), Fig. 3b")
    return im

@lru_cache
def next_step(complete):
    im=page("Joint signal and noise inference",19)
    label(im,73,120,"Next step for a stochastic gravitational-wave background",29,MUTED)
    formula(im,178,315,r"\mathbf{S}_{\mathrm{XYZ}}(f)=\mathbf{S}_{\mathrm{noise}}(f)+\mathbf{S}_{\mathrm{GW}}(f)",82,955)
    if complete:
        d=ImageDraw.Draw(im);d.line((175,410,1095,410),fill=LINE,width=2)
        label(im,635,468,"We can fit the instrumental and background matrices",34,INK,True,"mt")
        label(im,635,525,"in one likelihood for the three channels.",32,INK,False,"mt")
    ref(im,"Independent signal and instrumental noise contributions")
    return im

def frame(n,t):
    build={15:overview,17:compare,18:zoom,19:next_step}[n]
    u=ease(t,1.55,.50)
    if u==0:return build(False)
    if u==1:return build(True)
    return Image.blend(build(False),build(True),u)

