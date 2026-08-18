from __future__ import annotations
from dataclasses import asdict, dataclass
from fractions import Fraction
from math import cos, radians, sin
from shapely.affinity import rotate, translate
from shapely.geometry import Polygon
from shapely.ops import unary_union
from app.models import Animation, DirectorPlan, Idea, Script, ScriptLine, Storyboard, StoryboardScene

Point = tuple[int, int]
PIECES: dict[str, tuple[Point, ...]] = {
    "red": ((0, 0), (8, 0), (8, 3)),
    "blue": ((0, 0), (5, 0), (5, 2)),
    "yellow": ((0, 0), (5, 0), (5, 1), (3, 1), (3, 2), (0, 2)),
    "green": ((5, 0), (3, 0), (3, 1), (0, 1), (0, 2), (5, 2)),
}

@dataclass(frozen=True)
class PieceTransform:
    piece_id: str; rotation_deg: int; translation_x: int; translation_y: int

@dataclass(frozen=True)
class Arrangement:
    id: str; transforms: tuple[PieceTransform, ...]; outer_boundary: tuple[Point, ...]
    expected_hole: tuple[int, int, int, int] | None = None

ARRANGEMENT_A = Arrangement("A", (
    PieceTransform("red",0,0,0), PieceTransform("yellow",0,8,0),
    PieceTransform("green",0,8,1), PieceTransform("blue",0,8,3)),
    ((0,0),(13,0),(13,5),(8,3)))
ARRANGEMENT_B = Arrangement("B", (
    PieceTransform("red",0,5,2), PieceTransform("yellow",0,5,0),
    PieceTransform("green",0,8,0), PieceTransform("blue",0,0,0)),
    ((0,0),(13,0),(13,5),(5,2)), (10,0,11,1))
ARRANGEMENTS = {"A": ARRANGEMENT_A, "B": ARRANGEMENT_B}

def polygon_area(points):
    return abs(sum(Fraction(x1*y2-x2*y1,2) for (x1,y1),(x2,y2) in zip(points,points[1:]+points[:1])))

def transformed_piece(t: PieceTransform) -> Polygon:
    return translate(rotate(Polygon(PIECES[t.piece_id]),t.rotation_deg,origin=(0,0)),t.translation_x,t.translation_y)

def arrangement_polygons(a: Arrangement) -> dict[str, Polygon]:
    return {t.piece_id:transformed_piece(t) for t in a.transforms}

def arrangement_union(a: Arrangement):
    return unary_union(list(arrangement_polygons(a).values()))

def actual_holes(a: Arrangement):
    return Polygon(a.outer_boundary).difference(arrangement_union(a))

def discrepancy_region():
    return Polygon(ARRANGEMENT_B.outer_boundary).difference(Polygon(ARRANGEMENT_A.outer_boundary))

def magnified_discrepancy_points(factor=5):
    points=list(discrepancy_region().exterior.coords)[:-1]
    return [(x, 5*Fraction(str(x))/13+factor*(Fraction(str(y))-5*Fraction(str(x))/13)) for x,y in points]

def rotated_footprint(angle_deg):
    angle=radians(angle_deg)
    return (13*abs(cos(angle))+5*abs(sin(angle)),13*abs(sin(angle))+5*abs(cos(angle)))

def choose_presentation_angle(minimum=65,maximum=78,safe_width=7.04,safe_height=11.2,preferred=72):
    candidates=[]
    for angle in range(minimum,maximum+1):
        width,height=rotated_footprint(angle); scale=min(safe_width/width,safe_height/height)
        score=scale-.012*abs(angle-preferred)
        candidates.append((score,angle,scale,width,height))
    return max(candidates)[1:]

def arrangement_payload(a: Arrangement):
    result=asdict(a); result["piece_polygons"]={k:list(map(list,p.exterior.coords[:-1])) for k,p in arrangement_polygons(a).items()}
    result["union_area"]=arrangement_union(a).area; result["computed_gap"]=actual_holes(a).wkt; return result

def geometry_verification():
    areas={n:polygon_area(p) for n,p in PIECES.items()}; overlaps={}
    for key,a in ARRANGEMENTS.items():
        ps=list(arrangement_polygons(a).values()); overlaps[key]=sum(x.intersection(y).area for i,x in enumerate(ps) for y in ps[i+1:])
    hole=actual_holes(ARRANGEMENT_B)
    return {"areas":areas,"total":sum(areas.values()),"unions":{k:arrangement_union(v).area for k,v in ARRANGEMENTS.items()},
        "overlaps":overlaps,"hole_bounds":hole.bounds,"hole_area":hole.area,"slopes":(Fraction(3,8),Fraction(2,5)),"sliver_area":discrepancy_region().area}

def missing_square_content():
    idea=Idea(title="Куда исчез квадрат?",premise="Те же четыре точные детали меняют вогнутую псевдогипотенузу на выпуклую")
    durations=[.3,1.15,.75,.75,1.4,1.55,3.2,1.55,1.0,1.7]
    ids=["assembled","rearrange","hole","same","kink","slopes","boundaries","sliver","reconstruct","final"]
    captions=["","","ОТКУДА ДЫРКА?","ТЕ ЖЕ 4 ДЕТАЛИ","ОНА НЕ ПРЯМАЯ","3/8 ≠ 2/5","","= 1","","ЭТО НЕ ТРЕУГОЛЬНИК"]
    script=Script(title=idea.title,lines=[ScriptLine(text=c or i,estimated_duration=d) for i,c,d in zip(ids,captions,durations)])
    start=0; scenes=[]
    for i,d,c in zip(ids,durations,captions):
        scenes.append(StoryboardScene(id=i,start_time=start,duration=d,voice_text="",visual_type=i,objects=list(PIECES),animations=[Animation(component=i)],camera="dynamic",caption=c,importance="critical")); start+=d
    director=DirectorPlan(hook_visual="canonical arrangement A on aligned 13x5 grid at frame zero",hook_voice="",viewer_question="Откуда дырка?",curiosity_gap="same rigid pieces leave an exact unit cell",visual_metaphor="computed one-unit boundary sliver moves into the real hole",pace="16.5-second silent cut",payoff="the pseudo-hypotenuse bends because 3/8 differs from 2/5",emotion_curve=["recognition","shock","proof","inspection","resolution"],camera_strategy="full-width grid, junction macro, wide reconstruction",transition_strategy="exact translations sourced from arrangement transforms")
    return idea,script,director,Storyboard(scenes=scenes)
