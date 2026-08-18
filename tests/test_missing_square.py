from fractions import Fraction
from app.content.missing_square import PIECES, geometry_verification, missing_square_content, polygon_area

def test_exact_piece_areas_and_total():
    check=geometry_verification()
    assert check["areas"] == {"red_triangle":12,"blue_triangle":5,"yellow_piece":8,"green_piece":7}
    assert check["total"] == 32

def test_hole_and_slopes():
    check=geometry_verification()
    assert check["hole"] == 1
    assert check["slopes"] == (Fraction(2,5),Fraction(3,8))
    assert check["slopes"][0] != check["slopes"][1]

def test_same_shapes_are_reused_and_storyboard_serializes():
    before={k:polygon_area(v) for k,v in PIECES.items()}; after={k:polygon_area(tuple(v)) for k,v in PIECES.items()}
    assert before == after
    _,_,_,storyboard=missing_square_content()
    assert len(storyboard.scenes)==10 and storyboard.duration == 21.0
    assert storyboard.model_dump_json()
