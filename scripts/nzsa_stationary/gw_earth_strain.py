from manim import *
import numpy as np

INK="#132338"; MUTED="#456078"; BLUE="#2E63A1"; TEAL="#007A6F"; WAVE="#318D9A"
config.background_color=WHITE

def title(words):
    return Text(words,font="Liberation Sans",weight=BOLD,font_size=49,color=INK).to_corner(UL,buff=.54)

def label(words,size=29,color=MUTED):
    return Text(words,font="Liberation Sans",font_size=size,color=color)

class BinaryToEarth(Scene):
    def construct(self):
        h=title("Gravitational waves")
        self.add(h)
        origin=np.array([-3.80,-.08,0.0]); dest=np.array([4.38,-.08,0.0])
        dots_r=[.37,.28]
        def body(r,c):
            return VGroup(Circle(radius=r+.12,stroke_width=0,fill_color=c,fill_opacity=.12),
                          Circle(radius=r,stroke_width=0,fill_color=c,fill_opacity=1),
                          Dot(LEFT*r*.27+UP*r*.28,radius=r*.17,color=WHITE,fill_opacity=.76))
        p=body(dots_r[0],INK).move_to(origin)
        q=body(dots_r[1],BLUE).move_to(origin+RIGHT*1.52)
        self.play(FadeIn(p,shift=UP*.12),run_time=.55)
        self.wait(.44)
        self.play(FadeIn(q,shift=LEFT*.18),p.animate.move_to(origin+LEFT*.72),run_time=.75)
        orbit=Ellipse(width=3.47,height=1.87,stroke_color="#DCE5EC",stroke_width=2).move_to(origin).set_z_index(-1)
        tag=label("Orbiting compact objects",25).move_to(origin+DOWN*1.79)
        self.play(Create(orbit),FadeIn(tag),run_time=.59)
        t=ValueTracker(0)
        def primary(m):
            a=t.get_value()*2.5
            m.move_to(origin+np.array([-.72*np.cos(a),-.39*np.sin(a),0]))
        def secondary(m):
            a=t.get_value()*2.5
            m.move_to(origin+np.array([1.52*np.cos(a),.82*np.sin(a),0]))
        p.add_updater(primary); q.add_updater(secondary)
        # A cutaway of outward-moving fronts, not concentric infographic rings.
        wave_tag=label("Waves travel outward",25,TEAL).move_to([.29,2.06,0])
        fronts=VGroup()
        for j in range(9):
            def front(j=j):
                age=t.get_value()-0.79*j
                x=-1.98+age*1.80
                alpha=float(np.clip(age/.34,0,1)*np.clip((4.87-x)/.52,0,1)*.78)
                if alpha<.001:
                    return Line([0,0,0],[0,.01,0]).set_stroke(opacity=0)
                height=min(.58+.27*age,1.30)
                pts=[np.array([x-.32*(u/height)**2, u-.08,0]) for u in np.linspace(-height,height,21)]
                return VMobject().set_points_smoothly(pts).set_stroke(WAVE,3.1,opacity=alpha)
            fronts.add(always_redraw(front))
        self.add(fronts); fronts.set_z_index(-1)
        self.play(t.animate.set_value(1.8),FadeIn(wave_tag),run_time=1.8,rate_func=linear)
        globe=Circle(radius=.92,color=BLUE,stroke_width=2,fill_color="#DFEEF6",fill_opacity=1).move_to(dest)
        lat=Ellipse(width=1.77,height=.69,color="#AAC9DF",stroke_width=1.4).move_to(dest)
        lon=Ellipse(width=.76,height=1.82,color="#AAC9DF",stroke_width=1.4).move_to(dest)
        def station(x,y):
            return VMobject().set_points_as_corners([dest+np.array([x,y+.25,0]),dest+np.array([x,y,0]),dest+np.array([x+.25,y,0])]).set_stroke(BLUE,5)
        s=VGroup(station(-.48,.13),station(.04,-.34),station(.34,.29))
        earth=VGroup(globe,lat,lon,s).set_z_index(2)
        ground=label("Ground detectors",25).move_to(dest+DOWN*1.79)
        self.play(t.animate.set_value(3.15),FadeIn(earth),FadeIn(ground),run_time=1.35,rate_func=linear)
        rest=earth.copy()
        arrival=(dest[0]+1.98)/1.80
        def strain_view(m):
            tau=t.get_value()-arrival
            envelope=smooth(float(np.clip(tau/.42,0,1)))*smooth(float(np.clip((8.52-t.get_value())/.47,0,1)))
            h=0.235*envelope*np.sin(TAU*tau/1.58)
            deformed=rest.copy().stretch(1+h,0,about_point=dest).stretch(1-h,1,about_point=dest)
            m.become(deformed)
        earth.add_updater(strain_view)
        self.play(t.animate.set_value(8.50),run_time=5.35,rate_func=linear)
        self.wait(.52)
