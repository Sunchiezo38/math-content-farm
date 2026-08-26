from pathlib import Path

from app.manim_engine.recipes.registry import register

@register("odd_squares_v1")
class OddSquaresRecipe:
    recipe_id = "odd_squares_v1"

    def scene_file(self) -> Path:
        return Path(__file__).resolve().parents[1] / "scenes" / "odd_squares_short.py"

    def scene_name(self) -> str:
        return "OddSquaresShort"

    def hook_visual_spec(self, hook):
        return {"archetype": hook.archetype, "mode": hook.opening_visual_action}

    @staticmethod
    def stage_state(n:int)->dict:
        if n<1: raise ValueError("stage must be positive")
        return {"stage":n,"total_cells":n*n,"new_cells":2*n-1,"side_length":n,"equality":f"1 + 3 + 5 + 7 = 4²" if n==4 else f"Σ нечётных = {n}²"}
