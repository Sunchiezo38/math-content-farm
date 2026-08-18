from math import pi, sqrt
import numpy as np
import pytest

from app.content.reuleaux import BEATS, reuleaux_content
from app.content.sample_content import sample_content
from app.manim_engine.reuleaux_geometry import ARC_SPECS, SIDE, VERTICES, arc_angles, boundary_points, support_corrected, support_width
from app.storyboard.reuleaux import reuleaux_storyboard


def test_equilateral_vertices_and_arc_definitions_are_exact():
    sides=[np.linalg.norm(VERTICES[(i+1)%3]-VERTICES[i]) for i in range(3)]
    assert sides == pytest.approx([SIDE]*3, abs=1e-12)
    assert len(ARC_SPECS) == 3
    for center, first, second in ARC_SPECS:
        assert np.linalg.norm(VERTICES[first]-VERTICES[center]) == pytest.approx(SIDE, abs=1e-12)
        assert np.linalg.norm(VERTICES[second]-VERTICES[center]) == pytest.approx(SIDE, abs=1e-12)
        _, sweep=arc_angles((center,first,second))
        assert abs(sweep) == pytest.approx(pi/3, abs=1e-12)


def test_constant_width_over_at_least_720_orientations():
    widths=[support_width(theta) for theta in np.linspace(0,2*pi,720,endpoint=False)]
    assert max(abs(width-SIDE) for width in widths) < 1e-10


def test_support_correction_touches_fixed_rails_without_scale_change():
    canonical=boundary_points(720)
    canonical_edges=np.linalg.norm(np.diff(canonical,axis=0),axis=1)
    for theta in np.linspace(0,2*pi,73,endpoint=False):
        points,_,left,right=support_corrected(theta,3.05,720)
        assert points[:,0].min() == pytest.approx(-3.05, abs=2e-6)
        assert points[:,0].max() == pytest.approx(3.05, abs=2e-6)
        assert left[0] == pytest.approx(-3.05, abs=2e-5)
        assert right[0] == pytest.approx(3.05, abs=2e-5)
        assert np.median(np.linalg.norm(np.diff(points,axis=0),axis=1)) == pytest.approx(3.05*np.median(canonical_edges), rel=1e-10)


def test_threefold_symmetry_restores_boundary_and_translation():
    start,shift0,_,_=support_corrected(0,3.05,720)
    end,shift1,_,_=support_corrected(2*pi/3,3.05,720)
    # Point order rotates by one arc; sorted radial coordinates avoid relying on sampling order.
    assert sorted(map(tuple,np.round(start,8))) == sorted(map(tuple,np.round(end,8)))
    assert shift0 == pytest.approx(shift1, abs=1e-10)


def test_storyboard_and_content_registration_preserve_old_content():
    assert sum(duration for _,duration in BEATS) == pytest.approx(11.4)
    assert reuleaux_storyboard().duration == pytest.approx(11.4)
    assert reuleaux_content()[0].title.startswith("Почему")
    assert sample_content()[0].title
