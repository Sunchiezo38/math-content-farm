from manim import *

class SafeAreaFrame(Rectangle):
    def __init__(self, debug=False, **kwargs): super().__init__(width=6.2,height=9.7,color=RED,stroke_opacity=.45 if debug else 0,**kwargs)
class HeroGeometry(VGroup):
    def fit_safe(self,max_width=5.8): self.set_width(min(self.width,max_width)); return self
class FixedGuides(VGroup): pass
class PointMarker(VGroup):
    def __init__(self,point=ORIGIN,label=None,active=True,**kwargs):
        super().__init__(Dot(point,color=YELLOW if active else GREY,**kwargs));
        if label: self.add(Text(label,font_size=24).next_to(self[0],UP))
class SegmentMeasure(VGroup): pass
class AngleOrArcMarker(VGroup): pass
class TracePath(TracedPath): pass
class MathLabel(Text):
    def __init__(self,text,**kwargs): super().__init__(text,font_size=kwargs.pop("font_size",36),weight=BOLD,**kwargs)
class ProofHighlight(SurroundingRectangle): pass
class LayerGroup(dict):
    NAMES=("background","guides","geometry","proof","labels","hook_text")
    def __init__(self): super().__init__((name,VGroup()) for name in self.NAMES)
