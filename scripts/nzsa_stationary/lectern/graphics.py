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
SECONDS = {14: 12, 15: 8}
NAMES = {14:"NZSA - 14 - VI warm-starts NUTS", 15:"NZSA - 15 option - Full LISA XYZ matrix"}
INK, MUTED, BLUE, TEAL = "#132338", "#456078", "#2E63A1", "#007A6F"
WHITE, LINE = "#FFFFFF", "#D9E5ED"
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


