from fractions import Fraction

from app.models import Animation, DirectorPlan, Idea, Script, ScriptLine, Storyboard, StoryboardScene

PIECES = {
    "red_triangle": ((0, 0), (8, 0), (8, 3)),
    "blue_triangle": ((0, 0), (5, 0), (5, 2)),
    "yellow_piece": ((0, 0), (5, 0), (5, 1), (3, 1), (3, 2), (0, 2)),
    "green_piece": ((0, 0), (2, 0), (2, 1), (5, 1), (5, 2), (0, 2)),
}

def polygon_area(points):
    return abs(sum(Fraction(x1*y2-x2*y1, 2) for (x1,y1),(x2,y2) in zip(points, points[1:]+points[:1])))

def geometry_verification():
    areas = {name: polygon_area(points) for name, points in PIECES.items()}
    return {"areas": areas, "total": sum(areas.values()), "hole": Fraction(1),
            "slopes": (Fraction(2, 5), Fraction(3, 8))}

def missing_square_content():
    idea = Idea(title="Куда исчез квадрат?", premise="Те же четыре детали создают клетку из-за ломаной псевдогипотенузы")
    durations = [0.45, 1.75, 1.2, 2.2, 1.9, 2.7, 2.6, 3.4, 2.6, 2.2]
    ids = ["cold_open","rearrange","hole_reveal","same_pieces","compare","kink","slopes","sliver","reconstruct","final"]
    captions = ["","","ОТКУДА ВЗЯЛАСЬ ДЫРКА?","ТЕ ЖЕ 4 ДЕТАЛИ","","ЭТА ЛИНИЯ НЕ ПРЯМАЯ","2/5 ≠ 3/8","","","ЭТО НЕ ТРЕУГОЛЬНИК"]
    script = Script(title=idea.title, lines=[ScriptLine(text=c or i, estimated_duration=d) for i,c,d in zip(ids,captions,durations)])
    start=0; scenes=[]
    for i,d,c in zip(ids,durations,captions):
        scenes.append(StoryboardScene(id=i,start_time=start,duration=d,voice_text="",visual_type=i,objects=list(PIECES),animations=[Animation(component=i)],camera="dynamic",caption=c,importance="critical" if i in {"hole_reveal","sliver","final"} else "high")); start += d
    director = DirectorPlan(hook_visual="assembled geometry on frame zero",hook_voice="",viewer_question="Откуда взялась дырка?",curiosity_gap="same four pieces, different apparent area",visual_metaphor="thin sliver folds into the unit square",pace="visual event every 1.5–3 seconds",payoff="the outer boundary is not a triangle",emotion_curve=["recognition","shock","verification","inspection","reveal"],camera_strategy="wide, hole push, macro kink, composed reset",transition_strategy="continuous piece transforms with stable colors")
    return idea, script, director, Storyboard(scenes=scenes)
