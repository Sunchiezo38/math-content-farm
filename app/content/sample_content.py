from app.models import DirectorPlan, Idea, Script, ScriptLine


def sample_content():
    idea = Idea(title="Почему 0.999... = 1", premise="Предполагаемый зазор между числами схлопывается")
    script = Script(title=idea.title, lines=[
        ScriptLine(text="Между этими двумя числами, кажется, должен быть хотя бы крошечный зазор.", estimated_duration=3.0),
        ScriptLine(text="Но попробуй найти хотя бы одно число между ними.", estimated_duration=3.0),
        ScriptLine(text="Назовём это число икс. Умножим на десять и вычтем исходное равенство.", estimated_duration=8.0),
        ScriptLine(text="Получаем девять икс равно девяти. Значит, икс равен единице.", estimated_duration=6.0),
        ScriptLine(text="Это две разные записи одного и того же числа.", estimated_duration=4.0),
    ])
    director = DirectorPlan(hook_visual="tiny glowing gap between 0.999... and 1", hook_voice=script.lines[0].text, viewer_question="Есть ли число между ними?", curiosity_gap="Интуиция ожидает 0.999... < 1", visual_metaphor="glowing gap collapses", pace="fast", payoff="both representations collapse into one point", emotion_curve=["intuition", "doubt", "investigation", "reveal"], camera_strategy="progressive zoom then reset", transition_strategy="semantic object transformations")
    return idea, script, director

