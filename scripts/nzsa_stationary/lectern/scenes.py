from manim import Scene, ImageMobject, ValueTracker, config, linear
import numpy as np
from .render import SECONDS, frame
from .artwork import artwork as checkpoint_frame
SECONDS={**SECONDS,9:11,13:8}
def artwork(n,t):
    return checkpoint_frame(n,t) if n in (9,13) else frame(n,t)

def play_art(scene, number):
    timer=ValueTracker(0)
    plate=ImageMobject(np.asarray(artwork(number,0))).scale_to_fit_height(config.frame_height)
    def update(frame):
        frame.pixel_array=np.array(artwork(number,timer.get_value()).convert("RGBA"))
    plate.add_updater(update)
    scene.add(plate)
    scene.play(timer.animate.set_value(SECONDS[number]),run_time=SECONDS[number],rate_func=linear)

class VIWarmStartsNUTS(Scene):
    def construct(self):
        play_art(self,14)

class LISAPosterior(Scene):
    def construct(self):
        play_art(self,15)

class CoarseGraining(Scene):
    def construct(self):
        play_art(self,9)

class CholeskyLikelihood(Scene):
    def construct(self):
        play_art(self,13)

class NoiseComparison(Scene):
    def construct(self):
        play_art(self,17)

class CoherenceZoom(Scene):
    def construct(self):
        play_art(self,18)

class JointInference(Scene):
    def construct(self):
        play_art(self,19)

