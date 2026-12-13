"""Seeded slice-based NUTS on the simple shared contour target. Hoffman & Gelman, Algorithm 6."""
from functools import lru_cache
import numpy as np
from scipy.optimize import minimize
from PIL import ImageDraw
from .graphics import page,label,ease,circle,INK,MUTED,BLUE,TEAL,WHITE,LINE

SX,SY,B=1.1,.58,.35
angle=np.linspace(0,2*np.pi,220)
def U(q):
    x,y=q
    return .5*((x/SX)**2+((y-B*(x*x-SX*SX))/SY)**2)

def grad(q):
    x,y=q
    z=y-B*(x*x-SX*SX)
    return np.array([x/SX**2-2*B*x*z/SY**2,z/SY**2])

def fit():
    # Exact Gaussian moments give the reverse KL up to a constant.
    def kl(v):
        mx,my,lsx,lsy=v
        vx,vy=np.exp(2*np.array([lsx,lsy]))
        residual=(my-B*(mx*mx+vx-SX*SX))**2
        curvature=B*B*(2*vx*vx+4*mx*mx*vx)
        return .5*((mx*mx+vx)/SX**2+(vy+residual+curvature)/SY**2)-lsx-lsy
    initial=np.array([-.95,.82,np.log(.42),np.log(.97)])
    history=[initial]
    opt=minimize(kl,initial,method="BFGS",callback=lambda v:history.append(v.copy()))
    assert opt.fun<kl(initial) and np.linalg.norm(opt.jac)<1e-4
    return np.array(history+[opt.x])
FIT=fit()

def outward(a,b):
    dq=b[0]-a[0]
    return dq@a[1]>=0 and dq@b[1]>=0

def transition(q,rng):
    p=rng.normal(size=2)
    start=(q.copy(),p)
    log_slice=-U(q)-p@p/2-rng.exponential()
    edges=[]
    def tree(state,sign,depth):
        if depth==0:
            pos,mom=state
            step=sign*.22
            half=mom-step/2*grad(pos)
            moved=pos+step*half
            end=(moved,half-step/2*grad(moved))
            joint=-U(moved)-end[1]@end[1]/2
            edges.append((pos.copy(),moved.copy()))
            return end,end,moved,int(log_slice<=joint),joint>=log_slice-1000
        lo,hi,selected,n,active=tree(state,sign,depth-1)
        if active:
            l2,h2,q2,n2,active=tree(lo if sign<0 else hi,sign,depth-1)
            if sign<0: lo=l2
            else: hi=h2
            if n2 and rng.random()<n2/(n+n2): selected=q2
            n+=n2
            active=active and outward(lo,hi)
        return lo,hi,selected,n,active
    lo=hi=start
    n=1
    selected=q.copy()
    for depth in range(7):
        sign=rng.choice([-1,1])
        l2,h2,cand,n2,active=tree(lo if sign<0 else hi,sign,depth)
        if sign<0: lo=l2
        else: hi=h2
        if active and rng.random()<min(1,n2/n): selected=cand
        n+=n2
        if not active or not outward(lo,hi): break
    return np.array(edges),selected

def chain(seed):
    rng=np.random.default_rng(seed)
    guide=FIT[-1]
    initial=guide[:2]+rng.normal(size=2)*np.exp(guide[2:])
    q=initial.copy()
    steps=[]
    for j in range(3):
        edges,q=transition(q,rng)
        steps.append((edges,q.copy()))
    return initial,steps
SEED=22
START,STEPS=chain(SEED)

def screen(panel,q):
    return np.asarray(q)*np.array([87,-80])+np.array([333+panel*612,431])

def line(draw,coords,color,width=2):
    draw.line([tuple(p) for p in coords],fill=color,width=width,joint="curve")

@lru_cache
def base():
    im=page("VI warm-starts NUTS",14)
    label(im,74,120,"The same illustrative posterior in both panels",27,MUTED)
    label(im,333,202,"Variational inference",32,TEAL,True,"mt")
    label(im,945,202,"No-U-Turn Sampler",32,BLUE,True,"mt")
    d=ImageDraw.Draw(im)
    d.line((640,200,640,565),fill=LINE,width=2)
    for r in (2.12,1.67,1.19,.72):
        x=r*SX*np.cos(angle)
        y=r*SY*np.sin(angle)+B*(x*x-SX*SX)
        pts=np.column_stack((x,y))
        for panel in (0,1): line(d,screen(panel,pts),"#AABBC7",2)
    return im

def frame(t):
    im=base().copy()
    d=ImageDraw.Draw(im)
    step=ease(t,.3,3.0)*(len(FIT)-1)
    k=min(int(step),len(FIT)-2)
    param=FIT[k]+(step-k)*(FIT[k+1]-FIT[k])
    for radius in (1,1.72):
        pts=param[:2]+radius*np.exp(param[2:])*np.column_stack((np.cos(angle),np.sin(angle)))
        line(d,screen(0,pts),TEAL,3)
    if t>=3.05:
        xy=screen(0,START)
        circle(d,*xy,8,TEAL,WHITE,2)
        u=ease(t,3.35,.8)
        if u:
            a=np.array([620,597])
            d.line((a[0]-25,a[1],a[0]+21,a[1]),fill=TEAL,width=3)
            d.polygon([(a[0]+22,a[1]-7),(a[0]+34,a[1]),(a[0]+22,a[1]+7)],fill=TEAL)
            right=screen(1,START)
            circle(d,*right,8,TEAL,WHITE,2)
    label(im,333,599,"Draw a starting point from the fit",25,INK,anchor="mm")
    label(im,945,599,"Follow Hamiltonian trajectories",25,INK,anchor="mm")
    for j,(edges,drawn) in enumerate(STEPS):
        start=4.2+j*2.05
        if t<start:break
        u=min(1,(t-start)/1.7)
        n=min(len(edges),int(u*len(edges)))
        for a,b in edges[:n]:
            pts=screen(1,np.array([a,b]))
            line(d,pts,"#85A6C8",2)
            circle(d,*pts[-1],2.4,BLUE)
        if n<len(edges):
            a,b=edges[n]
            xy=screen(1,a+(b-a)*(u*len(edges)-n))
            line(d,[screen(1,a),xy],BLUE,2)
            circle(d,*xy,4,BLUE)
        if u==1:
            circle(d,*screen(1,drawn),7,BLUE,WHITE,2)
    if t>5.9:
        circle(d,835,646,6,BLUE)
        label(im,851,646,"Retained draws",21,MUTED,anchor="lm")
    return im

