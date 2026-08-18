from app.models import DirectorPlan, Idea, Script, ScriptLine

CONTENT_ID = "reuleaux"
BEATS = [
    ("impossible_motion", 1.35), ("constant_width", 1.00),
    ("hidden_construction", 1.40), ("active_radius_proof", 2.80),
    ("payoff_loop", 3.65),
]


def reuleaux_content():
    idea = Idea(title="Почему эта фигура вращается как круг?", premise="Некруглая фигура сохраняет одну ширину между неподвижными рельсами")
    lines = [
        ScriptLine(text="Это не круг.", estimated_duration=1.35),
        ScriptLine(text="Но ширина не меняется.", estimated_duration=1.00),
        ScriptLine(text="Три дуги построены из трёх вершин.", estimated_duration=1.40),
        ScriptLine(text="Активная вершина меняется, но между опорами всегда один радиус.", estimated_duration=2.80),
        ScriptLine(text="Не круг, но ширина постоянна.", estimated_duration=3.65),
    ]
    script = Script(title=idea.title, lines=lines)
    director = DirectorPlan(
        hook_visual="Reuleaux triangle rotating between fixed rails with truthful contacts",
        hook_voice="", viewer_question="Почему рельсы не раздвигаются?",
        curiosity_gap="Некруглая граница имеет постоянную ширину",
        visual_metaphor="Один радиус всегда перекрывает зазор между опорами",
        pace="continuous motion, construction close-up, fast return",
        payoff="three equal-radius arcs explain the invariant",
        emotion_curve=["paradox", "proof", "reveal", "construction", "insight", "payoff", "loop"],
        camera_strategy="fixed portrait rails; object continuity throughout",
        transition_strategy="opacity, tracing, and support highlights on the same hero object",
    )
    return idea, script, director
