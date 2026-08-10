from app.models import Animation, Script, Storyboard, StoryboardScene


def build_storyboard(script: Script) -> Storyboard:
    specs = [
        ("hook", "comparison", ["0.999...", "1", "gap"], "camera_zoom", "high"),
        ("challenge", "question", ["?"], "camera_zoom", "high"),
        ("algebra_a", "equation", ["x = 0.999...", "10x = 9.999..."], "static", "high"),
        ("algebra_b", "equation", ["9x = 9", "x = 1"], "static", "high"),
        ("payoff", "number_line", ["0.999... = 1"], "camera_reset", "critical"),
    ]
    scenes, start = [], 0.0
    for line, spec in zip(script.lines, specs):
        scene_id, visual, objects, camera, importance = spec
        scenes.append(StoryboardScene(id=scene_id, start_time=start, duration=line.estimated_duration, voice_text=line.text, visual_type=visual, objects=objects, animations=[Animation(component=visual)], camera=camera, caption=line.text, importance=importance))
        start += line.estimated_duration
    return Storyboard(scenes=scenes)

