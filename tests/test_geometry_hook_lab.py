from math import pi
import pytest
from experiments.geometry_hook_lab.circle_slices import N,sector_area
from experiments.geometry_hook_lab.pythagorean import A,B,C,OUTER,ARR1,ARR2,leftover_areas,triangle_area
from experiments.geometry_hook_lab.reuleaux import SIDE,reuleaux_points,support_width

def test_circle_sector_geometry():
    assert N%2==0 and 2*pi/N==pytest.approx(pi/8)
    assert N*sector_area()==pytest.approx(pi*2.75**2)

def test_pythagorean_exact_areas():
    assert (A,B,C,OUTER)==(3,4,5,7)
    assert triangle_area()==6 and 4*triangle_area()==24
    assert leftover_areas()==(25,25) and A*A+B*B==C*C
    from shapely.geometry import Polygon
    for arrangement in (ARR1,ARR2):
        ps=[Polygon(p) for p in arrangement]
        assert sum(p.area for p in ps)==24
        assert sum(a.intersection(b).area for i,a in enumerate(ps) for b in ps[i+1:])==0

def test_reuleaux_three_radius_arcs_and_constant_width():
    points=reuleaux_points(360)
    assert len(points)==1080
    widths=[support_width(i*pi/36,points) for i in range(72)]
    assert max(abs(w-SIDE) for w in widths)<2e-4

def test_reuleaux_support_centering_fits_fixed_rails():
    import numpy as np
    from math import cos,sin
    p=reuleaux_points(240)
    for a in [0,.4,1.1,2.7]:
        r=np.array([[cos(a),-sin(a)],[sin(a),cos(a)]]);q=p@r.T;q[:,0]-=(q[:,0].min()+q[:,0].max())/2
        assert q[:,0].max()==pytest.approx(SIDE/2,abs=2e-4)
        assert q[:,0].min()==pytest.approx(-SIDE/2,abs=2e-4)
