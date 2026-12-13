"""Manim Community 0.19.1. Render from this directory, e.g.
manim -qm --fps 24 scenes.py Channels SpectralMatrix SplinePenalty SharedPosterior
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from manim import (Scene, ImageMobject, Group, VGroup, VMobject, Dot, Line, DashedLine,
                   Rectangle, RoundedRectangle, FadeIn, FadeOut, Create, Transform,
                   AnimationGroup, ValueTracker, linear, smooth, config)
import artwork as ar
config.background_color='#FFFFFF'
config.frame_height=8
config.frame_width=128/9
C=[ar.BLUE,ar.TEAL,ar.GOLD]
PX=90
def pos(x,y):return np.array([(x-640)/PX,(360-y)/PX,0])
def pic(im,x=0,y=0):
    m=ImageMobject(np.array(im));m.height=im.height/PX
    return m.move_to(pos(x+im.width/2,y+im.height/2))
def text(s,x,y,size=28,color=ar.INK,bold=False,center=False):
    f=ar.font(size,bold)
    w=math.ceil(f.getlength(s))+8
    im=Image.new('RGBA',(w,size+16));ar.label(im,(3,3),s,size,color,bold)
    return pic(im,x-w/2 if center else x-3,y-3)
def curve(x,y,color,width=3):
    m=VMobject(color=color,stroke_width=width)
    return m.set_points_as_corners([pos(a,b) for a,b in zip(x,y)])
def seg(x,y,u,v,col=ar.LINE,w=2):
    return Line(pos(x,y),pos(u,v),color=col,stroke_width=w)
def bead(x,y,c,r=4):return Dot(pos(x,y),radius=r/PX,color=c)
def box(x,y,w,h,fill,stroke='#FFFFFF',sw=1):
    return Rectangle(width=w/PX,height=h/PX,fill_color=fill,fill_opacity=1,
                     stroke_color=stroke,stroke_width=sw).move_to(pos(x,y))
def dash(x,y,u,v):
    return DashedLine(pos(x,y),pos(u,v),dash_length=.07,color=ar.MUTED,stroke_width=1.6)

# Simulated time series and exact complex DFT. Each channel shares the component at k=5.
N=160
t=np.arange(N)/N
signals=np.array([np.sin(2*np.pi*5*t+ph)+amp*np.cos(2*np.pi*k*t+2*ph)
                  for ph,amp,k in [(0,.48,8),(.65,.69,11),(1.12,.83,14)]])
coef=np.fft.rfft(signals,axis=1)/N
yb=[274,391,508]
def traces(x0=732):
    objs=[]
    for j,y in enumerate(yb):
        objs.extend([text('XYZ'[j],x0-43,y-18,30,C[j],True),seg(x0,y,x0+410,y)])
        for k in range(1,17):
            h=abs(coef[j,k])*104
            if h>1:objs.extend([seg(x0+k*24,y,x0+k*24,y-h,C[j],3.5),bead(x0+k*24,y-h,C[j],3.7)])
    objs.append(text('Fourier amplitude',x0+192,171,29,ar.MUTED,True,True))
    return Group(*objs)
def guide(x0):
    x=x0+120
    return Group(dash(x,198,x,531),pic(ar.equation(r'f_k',27,ar.MUTED),x-12,546))
class Channels(Scene):
    def construct(self):
        self.add(pic(ar.page('LISA’s three channels',6)))
        left=[text('Time',310,171,29,ar.MUTED,True,True)]
        for j,y in enumerate(yb):
            left.extend([text('XYZ'[j],82,y-18,30,C[j],True),seg(127,y,492,y),
                         curve(127+365*t,y-24*signals[j],C[j],3)])
        self.add(*left);self.wait(.75)
        arrow=Group(seg(535,385,657,385,ar.TEAL,3),seg(647,377,657,385,ar.TEAL,3),seg(647,393,657,385,ar.TEAL,3),
                    text('Fourier',595,320,21,ar.MUTED,True,True),text('transform',595,345,21,ar.MUTED,True,True))
        self.play(FadeIn(arrow),FadeIn(traces()),run_time=.85)
        self.wait(.8)
        self.play(FadeIn(guide(732)),run_time=.6)
        self.wait(3)
class SpectralMatrix(Scene):
    def construct(self):
        self.add(pic(ar.page('The spectral density matrix',7)))
        f=Group(traces(),guide(732))
        self.add(f);self.play(f.animate.shift(np.array([-588/PX,0,0])),run_time=.8)
        x0=751; dx=99;y0=262;dy=81
        # Plain channel-pair labels match the axes; the heading identifies S.
        def entry(i,j,fill):
            x=x0+j*dx;y=y0+i*dy
            return Group(box(x,y,92,73,fill),text('XYZ'[i]+'XYZ'[j],x,y-14,27,ar.INK,True,True))
        headings=[pic(ar.equation(r'S(f_k)',34),811,133)]
        for j in range(3):
            headings.extend([text('XYZ'[j],x0+j*dx,201,22,C[j],True,True),
                             text('XYZ'[j],672,y0+j*dy-12,22,C[j],True,True)])
        self.play(*[FadeIn(x) for x in headings],run_time=.45)
        diagonals=[entry(i,i,'#DDEAF6') for i in range(3)]
        diag_label=text('Power',1045,249,26,ar.BLUE,True)
        self.play(*[FadeIn(x) for x in diagonals],FadeIn(diag_label),run_time=.7)
        self.wait(.6)
        pair=[entry(0,1,'#C9E9E2'),entry(1,0,'#C9E9E2')]
        pair_label=text('Cross-power',1045,334,26,ar.TEAL,True)
        ex=pic(ar.equation(r'S_{XY}(f_k)\ \propto\ \mathbb{E}[d_X(f_k)\,d_Y(f_k)^*]',31),654,528)
        rings=[Dot(pos(264,yb[j]-abs(coef[j,5])*104),radius=.115,stroke_color=C[j],
                   stroke_width=2.8,fill_opacity=0) for j in [0,1]]
        self.play(*[FadeIn(x) for x in pair+rings],FadeIn(pair_label),FadeIn(ex),run_time=.8)
        self.wait(1.2)
        self.play(*[FadeIn(entry(i,j,'#E2F3EF')) for i,j in [(0,2),(2,0),(1,2),(2,1)]],*[FadeOut(r) for r in rings],run_time=.6)
        self.wait(2.85)

class CoarseGraining(Scene):
    def construct(self):
        a,b,c=ar.coarse_layers();self.add(pic(a));self.wait(2)
        self.play(FadeIn(pic(b)),run_time=.65);self.wait(2.1)
        self.play(FadeIn(pic(c)),run_time=.65);self.wait(5.6)
class Cholesky(Scene):
    def construct(self):
        a,b,c=ar.cholesky_layers();self.add(pic(a));self.wait(.9)
        self.play(FadeIn(pic(b)),run_time=.5);self.wait(1)
        self.play(FadeIn(pic(c)),run_time=.6);self.wait(4)

class SplinePenalty(Scene):
    def construct(self):
        im=ar.page('The smoothness penalty',12)
        ar.label(im,(130,132),'Log power',27,ar.MUTED)
        ar.dot(im,(797,145),5,ar.BLUE);ar.label(im,(812,131),'Simulated data',25,ar.MUTED)
        ar.stroke(im,[(1001,145),(1042,145)],ar.TEAL,4);ar.label(im,(1056,131),'Spline fit',25,ar.MUTED)
        for k,y in [(1,434),(2,336),(3,238)]:
            ar.stroke(im,[(130,y),(1152,y)],ar.LINE,1);ar.label(im,(115,y),str(k),22,ar.MUTED,False,'rm')
        ar.stroke(im,[(130,172),(130,493),(1152,493)],ar.MUTED,2)
        for k in range(0,11,2):
            x=130+102.2*k
            ar.label(im,(x,503),str(k),22,ar.MUTED,False,'mt')
        ar.label(im,(640,537),'Frequency (mHz)',25,ar.MUTED,False,'mt')
        ar.label(im,(640,590),'Curvature penalty',27,ar.INK,True,'mt')
        ar.label(im,(443,638),'Small',24,ar.MUTED,False,'rm');ar.label(im,(844,638),'Large',24,ar.MUTED,False,'lm')
        ar.stroke(im,[(470,638),(816,638)],ar.LINE,3)
        self.add(pic(im))
        mat,rhs,rough,B,g=ar.smooth_system();v=ValueTracker(0)
        def coords():
            phi=10**(-9+6.2*v.get_value())
            yy=B@np.linalg.solve(mat+phi*rough,rhs)
            return [pos(130+1022*a,b) for a,b in zip(g,yy)]
        line=VMobject(color=ar.TEAL,stroke_width=4).set_points_as_corners(coords())
        line.add_updater(lambda m:m.set_points_as_corners(coords()))
        self.add(line)
        self.add(*[bead(130+1022*x,y,ar.BLUE,4.4) for x,y in zip(ar.POINT_X,ar.POINT_Y)])
        knob=bead(470,638,ar.TEAL,7);knob.add_updater(lambda m:m.move_to(pos(470+346*v.get_value(),638)))
        self.add(knob);self.wait(2)
        self.play(v.animate.set_value(1),run_time=4.5,rate_func=smooth);self.wait(3.5)

class BayesianModel(Scene):
    def construct(self):
        a,b,c=ar.model_layers();self.add(pic(a));self.wait(1)
        self.play(FadeIn(pic(b)),run_time=.5);self.wait(1)
        self.play(FadeIn(pic(c)),run_time=.5);self.wait(5)

class SharedPosterior(Scene):
    def construct(self):
        a,b,c=ar.sampler_layers()
        self.add(pic(a));self.wait(.4)
        self.play(FadeIn(pic(b)),run_time=.85);self.wait(1.75)
        self.play(FadeIn(pic(c)),run_time=.55)
        xy=ar.screen(ar.STATES);path=curve(xy[:,0],xy[:,1],'#799CBC',2)
        points=[bead(x,y,ar.BLUE,3.3) for x,y in xy]
        self.add(points[0]);self.wait(.25)
        self.play(Create(path,rate_func=linear),AnimationGroup(*[FadeIn(p) for p in points[1:]],lag_ratio=1),
                  run_time=4.25,rate_func=linear)
        stop=text('Stop at a U-turn.',846,493,24,ar.BLUE,True)
        self.play(FadeIn(stop),run_time=.45)
        # A single illustrative retained state from the eligible interior, distinct from integrator steps.
        x,y=xy[len(xy)//2]; mark=Dot(pos(x,y),radius=.105,stroke_width=3,stroke_color=ar.GOLD,fill_opacity=0)
        retained=text('One retained draw',876,559,24,ar.GOLD,True)
        self.play(FadeIn(mark),FadeIn(retained),FadeIn(bead(855,570,ar.GOLD,5)),run_time=.55)
        self.wait(2.95)
class LISAResults(Scene):
    def construct(self):
        self.add(pic(ar.result_panel()));self.wait(7)

class BeijingBasis(Scene):
    def construct(self):
        # Beijing slide's actual seven weight handles and coloured basis curves.
        gif=Image.open(ar.ASSETS/'beijing-basis.gif')
        self.add(pic(ar.page('B-spline basis',11)))
        # The first half of the original loop builds the fit; the second half reverses it.
        gif.seek(0)
        def current():
            return gif.convert('RGB').resize((900,507),Image.Resampling.LANCZOS)
        im=pic(current(),190,135);self.add(im)
        index=ValueTracker(0);last=[0]
        def update(m):
            i=int(round(index.get_value()))
            if i!=last[0]:
                gif.seek(i);m.pixel_array=np.array(current().convert('RGBA'));last[0]=i
        im.add_updater(update)
        self.wait(.6);self.play(index.animate.set_value(84),run_time=5.9,rate_func=linear)
        self.wait(3.5);gif.close()

