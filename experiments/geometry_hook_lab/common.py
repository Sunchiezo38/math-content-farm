from manim import *

BG="#07090D"; WHITE2="#EEF5FF"; YELLOW="#FFD84D"; COLORS=("#FF5A67","#53B8FF","#FFD84D","#65F58B")
BASE_WIDTH=8.0

def title(text,size=60,color=WHITE2): return Text(text,font="Arial",font_size=size,color=color,weight=BOLD)

class PortraitHook(MovingCameraScene):
    def setup(self):
        super().setup(); self.camera.background_color=BG; self.camera.frame.set(width=BASE_WIDTH)
