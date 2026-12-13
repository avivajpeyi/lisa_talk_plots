"""Shared full-slide artwork, rendered at the delivered video's native resolution."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties

WIDTH, HEIGHT = 1280, 720
INK, MUTED, TEAL, BLUE, GOLD = '#132338', '#456078', '#007A6F', '#2E63A1', '#A85513'
LINE = '#D9E5ED'
ROOT = Path(__file__).resolve().parent

@lru_cache(maxsize=64)
def font(size, bold=False):
    from matplotlib import font_manager
    fname = font_manager.findfont(FontProperties(family='Liberation Sans', weight='bold' if bold else 'normal'))
    return ImageFont.truetype(fname, size)

def label(im, xy, s, size=28, color=INK, bold=False, anchor='lt'):
    ImageDraw.Draw(im).text(xy, s, font=font(size,bold), fill=color, anchor=anchor)

def page(title, slide):
    im = Image.new('RGB',(WIDTH,HEIGHT),'white')
    label(im,(72,52),title,46,INK,True)
    label(im,(1253,699),f'{slide:02}',20,MUTED,True,'rb')
    return im

@lru_cache(maxsize=100)
def equation(expr, size, color=INK):
    buf=BytesIO()
    math_to_image('$'+expr+'$',buf,dpi=144,prop=FontProperties(size=size/2),format='png',color=color)
    buf.seek(0)
    return Image.open(buf).convert('RGB')

def paste_eq(im, xy, expr, size=32, color=INK):
    im.paste(equation(expr,size,color),xy)

def stroke(im, xy, color, width=3):
    pts=[(float(x),float(y)) for x,y in xy]
    if len(pts)>1: ImageDraw.Draw(im).line(pts,fill=color,width=width,joint='curve')

def dot(im,xy,r,fill,outline=None,width=1):
    x,y=xy
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=width)

@lru_cache(maxsize=1)
def model_layers():
    base=page('The Bayesian model',13)
    x=288
    label(base,(72,162),'Likelihood',30,BLUE,True)
    paste_eq(base,(x,136),r'\log \mathcal{L}_{\eta}=-\frac{\eta}{\mathrm{ENBW}}\sum_h\left[m_h\log |S_h|+\frac{\mathrm{tr}(S_h^{-1}Y_h)}{T_b}\right]+C',35)
    label(base,(x,235),'Each bin pools its block periodograms into a single matrix.',24,MUTED)
    prior=base.copy()
    label(prior,(72,306),'Spline prior',30,TEAL,True)
    paste_eq(prior,(x,289),r'w_j\mid\phi_j\sim\mathcal{N}\!\left(0,(\phi_j\widetilde{P}_j)^{-1}\right)',36)
    paste_eq(prior,(x,364),r'\phi_j\mid\nu_j\sim\mathrm{Gamma}(\alpha_\phi,\nu_j\beta_\phi),\qquad \nu_j\sim\mathrm{Gamma}(\alpha_\nu,\beta_\nu)',32)
    post=prior.copy()
    stroke(post,[(72,478),(1208,478)],LINE,2)
    label(post,(72,536),'Posterior',30,INK,True)
    paste_eq(post,(x,506),r'p(w,\phi,\nu\mid Y)\propto \mathcal{L}_{\eta}(Y\mid S(w))\prod_j p(w_j\mid\phi_j)\,p(\phi_j\mid\nu_j)\,p(\nu_j)',31)
    return base,prior,post

# Banana-shaped posterior. In z=(x,y-b*(x*x-sx*sx)) the density is Gaussian.
SX,SY,BEND=1.1,.58,.35

def potential_gradient(q):
    x,y=q
    z=y-BEND*(x*x-SX*SX)
    return np.array([x/SX**2-2*BEND*x*z/SY**2,z/SY**2])

def path_states():
    # One forward trajectory segment. Stop when its endpoint momentum turns back.
    q=np.array([-1.6,1.35]); p=np.array([.45,-1.8])
    q0,p0=q.copy(),p.copy()
    states=[q.copy()]
    for _ in range(110):
        p-=.5*.105*potential_gradient(q)
        q+=.105*p
        p-=.5*.105*potential_gradient(q)
        states.append(q.copy())
        if (q-q0)@p<0 or (q-q0)@p0<0: break
    return np.array(states)

STATES=path_states()
def screen(pts):
    v=np.asarray(pts)
    return np.stack((457+130*v[...,0],445-93*v[...,1]),axis=-1)

def contour(radius):
    a=np.linspace(0,2*np.pi,401)
    x=radius*SX*np.cos(a)
    y=radius*SY*np.sin(a)+BEND*(x*x-SX*SX)
    return screen(np.column_stack((x,y)))

@lru_cache(maxsize=1)
def sampler_layers():
    base=page('VI and NUTS on the same posterior',14)
    for r,color in [(2.15,'#B1C3CE'),(1.63,'#B9CAD2'),(1.12,'#A9BEC8'),(.60,'#9DB3C0')]:
        stroke(base,contour(r),color,2)
    label(base,(457,641),'Posterior contours',23,MUTED,False,'mt')
    # A centred diagonal Gaussian guide. Its shape is deliberately simpler than the target.
    vi=base.copy()
    a=np.linspace(0,2*np.pi,241)
    # Reverse-KL optimum for a centred-in-x diagonal Gaussian on this target.
    vx=float(np.max(np.roots([4*BEND**2/SY**2,1/SX**2,-1])))
    my=BEND*(vx-SX**2)
    for r in [1.0,1.65]:
        pts=screen(np.column_stack((r*np.sqrt(vx)*np.cos(a),my+r*SY*np.sin(a))))
        for j in range(0,len(pts)-1,8): stroke(vi,pts[j:j+5],TEAL,3)
    label(vi,(846,205),'Variational inference',30,TEAL,True)
    label(vi,(846,253),'Fit a Gaussian approximation.',25)
    both=vi.copy()
    label(both,(846,365),'No-U-Turn Sampler',30,BLUE,True)
    label(both,(846,413),'Momentum carries the path.',25)
    label(both,(846,451),'The gradient bends it.',25)
    return base,vi,both

ASSETS=ROOT/'assets'
def crop_scaled(name, box, reference_width, width):
    source=Image.open(ASSETS/name).convert('RGB')
    scale=source.width/reference_width
    area=source.crop(tuple(round(v*scale) for v in box))
    return area.resize((width,round(width*area.height/area.width)),Image.Resampling.LANCZOS)

@lru_cache(maxsize=1)
def coarse_layers():
    base=page('Coarse-graining the periodogram',9)
    label(base,(72,647),'Vajpeyi et al. (2026), Fig. 1',19,MUTED)
    # Use the manuscript artwork itself; crop off algebra surrounding the diagram.
    label(base,(73,176),'Split the time series',30,INK,True)
    base.paste(crop_scaled('fig1.png',(48,60,269,218),1000,288),(76,261))
    b=base.copy()
    label(b,(444,176),'Sum across blocks',30,INK,True)
    b.paste(crop_scaled('fig1.png',(271,62,461,219),1000,257),(450,260))
    label(b,(455,525),'Fourier-transform each block.',24,MUTED)
    label(b,(455,557),'Add at each frequency.',24,MUTED)
    c=b.copy()
    label(c,(841,176),'Pool nearby frequencies',30,INK,True)
    bins=crop_scaled('fig1.png',(630,127,803,249),1000,316)
    c.paste(bins,(848,263))
    # Add transparent pairs to the original fine bins and their single pooled bin.
    overlay=Image.new('RGBA',c.size);d=ImageDraw.Draw(overlay)
    colors=[(35,130,122,62),(68,112,162,58),(189,117,47,55),(35,130,122,62)]
    for i,color in enumerate(colors):
        left=860+i*74
        d.rectangle((left,275,left+70,305),fill=color)
        d.rectangle((left,443,left+70,472),fill=color)
    c=Image.alpha_composite(c.convert('RGBA'),overlay).convert('RGB')
    label(c,(847,525),'Within bins where the',24,MUTED)
    label(c,(847,557),'spectrum varies slowly',24,MUTED)
    return base,b,c

@lru_cache(maxsize=1)
def cholesky_layers():
    a=Image.open(ASSETS/'cholesky.png').convert('RGB')
    b=a.copy()
    stroke(b,[(83,442),(542,442)],BLUE,3)
    label(b,(82,466),'Complex channel couplings',29,BLUE,True)
    c=b.copy()
    stroke(c,[(606,442),(992,442)],TEAL,3)
    label(c,(605,466),'Positive variances',29,TEAL,True)
    label(c,(82,557),'Splines model the couplings and log variances across frequency.',29,INK)
    return a,b,c

@lru_cache(maxsize=1)
def result_panel():
    im=page('LISA power spectra and coherence',18)
    label(im,(73,124),'Asymmetric instrument noise',27,MUTED)
    label(im,(185,188),'Power in X',30,INK,True)
    label(im,(610,188),'Coherence of Y and X',30,INK,True)
    # Same grid and frequency ticks for both published panels; restore the shared x axis.
    for x,box in [(65,(1,0,337,250)),(495,(1,258,337,509))]:
        im.paste(crop_scaled('fig3b.png',box,979,408),(x,245))
        # The published figure shares its x labels across rows. Restore them
        # from the four original tick positions, preserving the log-frequency scale.
        for column,exponent in zip([109,180,250,320],[-4,-3,-2,-1]):
            tick=equation(r'10^{'+str(exponent)+'}',21)
            cx=x+round((column-1)*408/336)
            im.paste(tick,(cx-tick.width//2,560))
        label(im,(x+260,606),'Frequency (Hz)',24,MUTED,False,'mt')
    im.paste(crop_scaled('fig3b.png',(682,17,965,149),979,265),(941,311))
    label(im,(72,675),'Vajpeyi et al. (2026), Fig. 3b  ·  Full XYZ fit',19,MUTED)
    return im

# Recover the delivered synthetic observations from their centres on slide 12.
# The original equally spaced x grid and the baseline 1-unit y ticks define the scale.
POINT_Y=np.array([272,290,272,284,256,265,294,279,242,367,282,297,312,275,253,298,319,275,301,267,275,373,299,304,339,321,327,310,308,376,378,384,368,386,367,364,304,266,284,286,303,252],float)
POINT_X=np.linspace(0,1,len(POINT_Y))
def smooth_system():
    from scipy.interpolate import BSpline
    degree=2;k=30
    knots=np.r_[[0]*degree,np.linspace(0,1,k-degree+1),[1]*degree]
    spl=BSpline(knots,np.eye(k),degree)
    # B'' is constant between knots for a quadratic spline. Integrate there exactly.
    cuts=np.unique(knots);d2=spl.derivative(2)((cuts[1:]+cuts[:-1])/2)
    rough=d2.T @ (np.diff(cuts)[:,None]*d2)
    B=spl(POINT_X);g=np.linspace(0,1,600)
    return B.T@B,B.T@POINT_Y,rough,spl(g),g

