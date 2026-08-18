from app.models import DirectorPlan, Idea, Script, ScriptLine

CONTENT_ID = "reuleaux"
BEATS = [
    ("impossible_motion", 1.55), ("constant_width", 1.20),
    ("hidden_triangle", 1.00), ("three_arcs", 1.70),
    ("one_radius", 1.70), ("motion_payoff", 2.50), ("loop", 1.75),
]


def reuleaux_content():
    idea = Idea(title="Почему эта фигура вращается как круг?", premise="Некруглая фигура сохраняет одну ширину между неподвижными рельсами")
    lines = [
        ScriptLine(text="Это не круг.", estimated_duration=1.55),
        ScriptLine(text="Но его ширина не меняется.", estimated_duration=1.20),
        ScriptLine(text="Внутри скрыт равносторонний треугольник.", estimated_duration=1.00),
        ScriptLine(text="Каждая дуга проведена из противоположной вершины одним и тем же радиусом.", estimated_duration=1.70),
        ScriptLine(text="Между опорами всегда ровно один такой радиус.", estimated_duration=1.70),
        ScriptLine(text="Поэтому фигура катится между прямыми и не застревает.", estimated_duration=2.50),
        ScriptLine(text="Не круг — но ширина постоянна.", estimated_duration=1.75),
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

