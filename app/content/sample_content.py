from app.models import DirectorPlan, Idea, Script, ScriptLine


def sample_content():
    idea = Idea(
        title="Почему 0.999... = 1",
        premise="Предполагаемый зазор между числами схлопывается",
    )
    script = Script(
        title=idea.title,
        lines=[
            ScriptLine(
                text="Кажется, между ноль целых девять в периоде и единицей есть крошечный зазор.",
                estimated_duration=3.4,
            ),
            ScriptLine(
                text="Но попробуй найти хотя бы одно число между ними.",
                estimated_duration=2.6,
            ),
            ScriptLine(
                text="Назовём это число иксом. Умножим на десять. Теперь вычтем исходный икс.",
                estimated_duration=5.3,
            ),
            ScriptLine(
                text="Бесконечные девятки сокращаются. Получаем девять икс равно девяти. Значит, икс равен единице.",
                estimated_duration=4.8,
            ),
            ScriptLine(
                text="Это не два почти одинаковых числа. Это две записи одного и того же числа.",
                estimated_duration=4.3,
            ),
        ],
    )
    director = DirectorPlan(
        hook_visual="giant 0.999... and 1 separated by a pulsing supposed gap",
        hook_voice=script.lines[0].text,
        viewer_question="Есть ли число между ними?",
        curiosity_gap="Интуиция ожидает 0.999... < 1",
        visual_metaphor="the supposed gap collapses into one point",
        pace="fast with six distinct visual states",
        payoff="both representations collide and become one equality",
        emotion_curve=["intuition", "doubt", "investigation", "destruction", "reveal"],
        camera_strategy="macro hook, gap zoom, reset, payoff collision",
        transition_strategy="semantic transforms and continuous visual anchors",
    )
    return idea, script, director
