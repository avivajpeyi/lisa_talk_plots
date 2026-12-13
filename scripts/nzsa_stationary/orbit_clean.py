"""Manim scenes for the Earth and LISA orbit and passing wave."""
from manim import *
import numpy as np

config.background_color = "#FFFFFF"
INK="#132338"; MUTED="#456078"; TEAL="#007A6F"; BLUE="#2E63A1"
LITE="#D9E5ED"; PALE="#F2F7F9"; GOLD="#A85513"; SUN="#F5C568"

def p(x,y): return np.array([x,y,0.])
def txt(s,x,y,size=27,c=INK,b=False):
    return Text(s,font="DejaVu Sans",font_size=size,color=c,
                weight=BOLD if b else NORMAL).move_to(p(x,y))
def seg(a,b,c=LITE,w=3):
    return Line(a,b,color=c,stroke_width=w)
def curve(points,c,w=4):
    return VMobject(color=c,stroke_width=w).set_points_as_corners(points)
def triangle(cx,cy,r,angle=0):
    return [p(cx+r*np.cos(a+angle),cy+r*np.sin(a+angle))
            for a in [PI/2,PI/2+TAU/3,PI/2+2*TAU/3]]
def ship(a,r=.12):
    return VGroup(Circle(radius=r,stroke_width=2.5,color=INK,
                         fill_color=PALE,fill_opacity=1).move_to(a),
                  Dot(a,radius=r*.38,color=INK))
def links(v,c=TEAL,w=3.5):
    return VGroup(*[seg(v[i],v[(i+1)%3],c,w) for i in range(3)])
def heading(s): return txt(s,0,3.24,42,b=True)
def note(s): return txt(s,0,-3.41,21,MUTED)

class OrbitAndScale(Scene):
    def construct(self):
        self.add(heading("LISA follows Earth around the Sun"))
        center=p(-3.33,-.23)
        def orbital(a):
            return center+p(2.20*np.cos(a),1.83*np.sin(a))
        self.add(Ellipse(width=4.4,height=3.66,color=LITE,stroke_width=3).move_to(center))
        self.add(Dot(center,radius=.32,color=SUN),txt("Sun",-3.33,-.78,23,MUTED))
        a=ValueTracker(.27)
        earth=always_redraw(lambda:Dot(orbital(a.get_value()),radius=.115,color=BLUE))
        ev=txt("Earth",0,0,25,BLUE,True)
        ev.add_updater(lambda m: m.move_to(orbital(a.get_value())+p(-.08,.31)))
        def small_points():
            c=orbital(a.get_value()-PI/9)
            return triangle(*c[:2],.28,a.get_value()*.5)
        small=always_redraw(lambda: VGroup(links(small_points(),TEAL,2),
                                      *[Dot(v,radius=.039,color=TEAL) for v in small_points()]))
        lv=txt("LISA",0,0,25,TEAL,True)
        lv.add_updater(lambda m:m.move_to(orbital(a.get_value()-PI/9)+p(.40,-.59)))
        self.add(earth,ev,small,lv)
        self.play(a.animate.set_value(1.22),run_time=2.6,rate_func=smooth)
        v=triangle(3.17,-.12,1.52)
        divider=seg(p(.11,-2.32),p(.11,1.95),LITE,2.5)
        self.play(FadeIn(divider),FadeIn(txt("Three spacecraft",3.17,2.00,27,MUTED,True)),
                  LaggedStart(*[FadeIn(ship(k)) for k in v],lag_ratio=.18),run_time=.65)
        roads=links(v)
        self.play(Create(roads),run_time=.72)
        self.play(FadeIn(txt("2.5 million km per arm",3.17,-1.51,30,TEAL,True)),run_time=.45)
        self.wait(1.7)

class StretchAndSqueeze(Scene):
    def construct(self):
        self.add(heading("A passing wave changes the distances"))
        phase=ValueTracker(0)
        ctr=p(-.46,-.27)
        base=[k+ctr for k in triangle(0,0,1.89)]
        def shift(q):
            amp=.145*phase.get_value()
            d=q-ctr
            return ctr+d*np.array([1-amp,1+amp,1])
        def moving():
            return [shift(q) for q in base]
        rest=VGroup(*[DashedLine(base[i],base[(i+1)%3],color=LITE,
                                  stroke_width=3,dash_length=.21) for i in range(3)])
        lab=txt("Undisturbed",4.23,1.04,26,MUTED)
        key=seg(p(2.64,1.03),p(3.07,1.03))
        self.add(rest,lab,key)
        def arms():
            v=moving()
            amt=phase.get_value()
            sign=np.asarray([(np.linalg.norm(v[(i+1)%3]-v[i])-
                  np.linalg.norm(base[(i+1)%3]-base[i])) for i in range(3)])
            return VGroup(*[seg(v[i],v[(i+1)%3],
                 TEAL if sign[i]>=0 else GOLD,4.8 if abs(amt)>.035 else 3.1) for i in range(3)])
        colors = VGroup(seg(p(2.64,.13),p(3.14,.13),TEAL,4.8),txt("Longer",4.03,.13,27,TEAL,True),
                        seg(p(2.64,-.80),p(3.14,-.80),GOLD,4.8),txt("Shorter",4.05,-.80,27,GOLD,True))
        self.add(always_redraw(arms),always_redraw(lambda: VGroup(*[ship(q) for q in moving()])))
        self.wait(.7)
        self.play(phase.animate.set_value(1),FadeIn(colors),run_time=1.25)
        self.wait(.7)
        self.play(phase.animate.set_value(-1),run_time=1.9)
        self.wait(.55)
        self.play(phase.animate.set_value(.85),run_time=1.6)
        self.wait(1.15)
