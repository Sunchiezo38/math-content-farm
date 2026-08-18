from app.content.reuleaux import BEATS
from app.models import Animation, Storyboard, StoryboardScene


def reuleaux_storyboard() -> Storyboard:
    visuals = ["support_rotation", "fixed_width", "triangle_reveal", "arc_construction", "radius_support", "payoff_rotation", "symmetry_loop"]
    objects = [["rails", "hero", "contacts"], ["width_bracket"], ["equilateral_triangle"], ["three_exact_arcs"], ["radius_s"], ["hero", "contacts"], ["hero", "rails"]]
    scenes=[]; start=0.0
    for (scene_id, duration), visual, objs in zip(BEATS, visuals, objects):
        scenes.append(StoryboardScene(id=scene_id, start_time=start, duration=duration, voice_text="", visual_type=visual, objects=objs, animations=[Animation(component=visual)], caption="", importance="high"))
        start += duration
    return Storyboard(scenes=scenes)
