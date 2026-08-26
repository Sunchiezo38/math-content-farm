import inspect
from manim import Dot, Line

from app.manim_engine.primitives import FixedGuides, HeroGeometry, LayerGroup, MathLabel, PointMarker, ProofHighlight, SafeAreaFrame, SegmentMeasure
from app.storyboard.compiler import SUPPORTED_PRIMITIVES


def test_all_supported_primitives_are_real_classes_without_pass_bodies():
    classes={c.__name__:c for c in (SafeAreaFrame,HeroGeometry,FixedGuides,PointMarker,SegmentMeasure,MathLabel,ProofHighlight)}
    assert SUPPORTED_PRIMITIVES==set(classes)
    assert all("pass" not in inspect.getsource(cls) for cls in classes.values())


def test_reusable_primitive_behavior():
    hero=HeroGeometry(Dot(),Dot().shift([4,0,0])).fit_safe(max_width=2)
    assert hero.width<=2.01
    assert len(FixedGuides.grid(2,3))==7
    marker=PointMarker(label="A",active=False).set_active(True); assert len(marker)==2
    measure=SegmentMeasure([0,0,0],[1,0,0],"1").follow([0,0,0],[2,0,0]); assert measure.segment.get_length()==2
    assert ProofHighlight(Dot()).width>0
    layers=LayerGroup().add("geometry",Dot()); assert len(layers.ordered())==6
