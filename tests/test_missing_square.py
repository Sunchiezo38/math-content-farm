from fractions import Fraction
from pathlib import Path
import pytest
from shapely.geometry import Polygon, box
from app.content.missing_square import (ARRANGEMENT_A, ARRANGEMENT_B, ARRANGEMENTS, PIECES,
    actual_holes, arrangement_polygons, arrangement_union, discrepancy_region,
    geometry_verification, missing_square_content, polygon_area, transformed_piece)

def edge_lengths(poly):
    pts=list(poly.exterior.coords); return sorted(round((b[0]-a[0])**2+(b[1]-a[1])**2,8) for a,b in zip(pts,pts[1:]))

def test_immutable_piece_areas_and_total_exact():
    check=geometry_verification()
    assert check["areas"] == {"red":12,"blue":5,"yellow":8,"green":7}
    assert check["total"] == 32

def test_every_transform_is_rigid_and_preserves_edges():
    for arrangement in ARRANGEMENTS.values():
        for t in arrangement.transforms:
            assert polygon_area(PIECES[t.piece_id]) == Fraction(str(transformed_piece(t).area))
            assert edge_lengths(Polygon(PIECES[t.piece_id])) == edge_lengths(transformed_piece(t))

def test_each_arrangement_uses_each_piece_once():
    for arrangement in ARRANGEMENTS.values():
        assert [t.piece_id for t in arrangement.transforms].count("red") == 1
        assert {t.piece_id for t in arrangement.transforms} == set(PIECES)

def test_no_positive_area_overlap_in_either_arrangement():
    check=geometry_verification(); assert check["overlaps"] == {"A":0.0,"B":0.0}

def test_unions_have_exact_piece_area():
    assert arrangement_union(ARRANGEMENT_A).area == 32
    assert arrangement_union(ARRANGEMENT_B).area == 32

def test_a_exactly_tiles_its_apparent_footprint():
    assert actual_holes(ARRANGEMENT_A).is_empty
    assert arrangement_union(ARRANGEMENT_A).equals(Polygon(ARRANGEMENT_A.outer_boundary))

def test_b_has_one_real_exact_unit_hole():
    hole=actual_holes(ARRANGEMENT_B)
    assert hole.equals(box(10,0,11,1)); assert hole.area == 1; assert hole.bounds == ARRANGEMENT_B.expected_hole

def test_outer_spans_are_13_by_5():
    for arrangement in ARRANGEMENTS.values():
        bounds=arrangement_union(arrangement).bounds
        assert bounds[2]-bounds[0] == 13 and bounds[3]-bounds[1] == 5

def test_triangle_slopes_are_exact_and_unequal():
    red=Fraction(3,8); blue=Fraction(2,5)
    assert red == geometry_verification()["slopes"][0]
    assert blue == geometry_verification()["slopes"][1] and red != blue

def bend(polyline):
    a,j,b=polyline
    return (j[0]-a[0])*(b[1]-a[1])-(j[1]-a[1])*(b[0]-a[0])

def test_pseudo_hypotenuse_bend_signs_are_opposite():
    assert bend(((0,0),(8,3),(13,5))) > 0
    assert bend(((0,0),(5,2),(13,5))) < 0

def test_computed_discrepancy_region_is_exactly_one():
    sliver=discrepancy_region(); assert sliver.area == 1
    assert not sliver.equals(box(*sliver.bounds))

def test_magnified_sliver_preserves_shared_endpoints():
    from app.content.missing_square import magnified_discrepancy_points
    points=magnified_discrepancy_points(5)
    assert any(Fraction(x)==0 and y==0 for x,y in points)
    assert any(Fraction(x)==13 and y==5 for x,y in points)

def test_one_unit_placement_error_is_detected():
    from dataclasses import replace
    moved=replace(ARRANGEMENT_B,transforms=tuple(replace(t,translation_x=t.translation_x+1) if t.piece_id=="yellow" else t for t in ARRANGEMENT_B.transforms))
    ps=list(arrangement_polygons(moved).values())
    assert sum(a.intersection(b).area for i,a in enumerate(ps) for b in ps[i+1:]) > 0 or actual_holes(moved).area != 1

def test_storyboard_duration_in_target_and_serializes():
    *_,storyboard=missing_square_content()
    assert 12.5 <= storyboard.duration <= 14.2
    assert storyboard.duration == 13.35 and storyboard.model_dump_json()

def test_frame_zero_source_adds_geometry_before_animation():
    source=Path("app/manim_engine/missing_square_scene.py").read_text(encoding="utf-8")
    assert "self.add(self.g,self.p)" in source
    assert source.index("self.add(self.g,self.p)") < source.index("self.rearrange()")

def test_cli_exposes_missing_square_content():
    source=Path("app/main.py").read_text(encoding="utf-8")
    assert 'choices=("sample", "missing_square")' in source

def test_vertical_camera_and_occupancy_scale():
    from app.manim_engine.missing_square_scene import BASE_FRAME_WIDTH, PRESENTATION_SCALE
    assert BASE_FRAME_WIDTH == 8.0
    assert PRESENTATION_SCALE > 0
    source=Path("app/manim_engine/missing_square_scene.py").read_text(encoding="utf-8")
    assert "set(width=config.frame_width)" not in source

def test_portrait_angle_optimizer_and_rotation_geometry():
    from app.content.missing_square import choose_presentation_angle, rotated_footprint
    angle,scale,width,height=choose_presentation_angle()
    assert 68 <= angle <= 75 and angle == 72
    assert scale > 0 and rotated_footprint(angle) == (width,height)

def test_presentation_rotation_preserves_distances_and_maps_hole():
    from math import hypot
    from app.manim_engine.missing_square_scene import PRESENTATION_SCALE,presentation_xy
    a=presentation_xy(10,0); b=presentation_xy(11,0)
    assert hypot(b[0]-a[0],b[1]-a[1]) == pytest.approx(PRESENTATION_SCALE)
    center=presentation_xy(10.5,.5)
    assert center[0] < 3.1
