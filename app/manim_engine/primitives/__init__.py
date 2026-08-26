from __future__ import annotations

from manim import *


class SafeAreaFrame(Rectangle):
    def __init__(self, debug=False, width=6.2, height=9.7, **kwargs):
        super().__init__(width=width, height=height, color=RED, stroke_opacity=.45 if debug else 0, **kwargs)


class HeroGeometry(VGroup):
    def fit_safe(self, max_width=5.8, max_height=7.2):
        factor=min(1.0,max_width/max(self.width,1e-9),max_height/max(self.height,1e-9))
        self.scale(factor); return self

    def place(self, point=ORIGIN):
        self.move_to(point); return self


class FixedGuides(VGroup):
    def __init__(self, *guides, color=GREY_B, stroke_width=2, **kwargs):
        super().__init__(**kwargs)
        for guide in guides:
            guide.set_stroke(color=color,width=stroke_width); self.add(guide)

    @classmethod
    def grid(cls, rows, columns, cell_size=1.0, **kwargs):
        lines=[];w=columns*cell_size;h=rows*cell_size
        for x in range(columns+1): lines.append(Line([x*cell_size-w/2,-h/2,0],[x*cell_size-w/2,h/2,0]))
        for y in range(rows+1): lines.append(Line([-w/2,y*cell_size-h/2,0],[w/2,y*cell_size-h/2,0]))
        return cls(*lines,**kwargs)


class PointMarker(VGroup):
    def __init__(self, point=ORIGIN, label=None, active=True, **kwargs):
        dot=Dot(point,color=YELLOW if active else GREY_B,**kwargs); parts=[dot]
        if label: parts.append(Text(label,font_size=24).next_to(dot,UP,buff=.12))
        super().__init__(*parts); self.dot=dot

    def set_active(self, active=True):
        self.dot.set_color(YELLOW if active else GREY_B); return self


class SegmentMeasure(VGroup):
    def __init__(self, start, end, label=None, color=YELLOW, **kwargs):
        segment=Line(start,end,color=color,**kwargs); parts=[segment]
        if label: parts.append(Text(label,font_size=24,color=color).next_to(segment,UP,buff=.12))
        super().__init__(*parts); self.segment=segment

    def follow(self, start, end):
        self.segment.put_start_and_end_on(start,end); return self


class MathLabel(Text):
    def __init__(self, text, **kwargs):
        super().__init__(text,font_size=kwargs.pop("font_size",36),weight=kwargs.pop("weight",BOLD),**kwargs)


class ProofHighlight(SurroundingRectangle):
    def __init__(self, target, **kwargs):
        super().__init__(target,color=kwargs.pop("color",YELLOW),buff=kwargs.pop("buff",.1),**kwargs)


class LayerGroup:
    NAMES=("background","guides","geometry","proof","labels","hook_text")
    def __init__(self): self._layers={name:VGroup() for name in self.NAMES}
    def __getitem__(self,name): return self._layers[name]
    def add(self,name,*mobjects): self._layers[name].add(*mobjects); return self
    def ordered(self): return VGroup(*(self._layers[name] for name in self.NAMES))
