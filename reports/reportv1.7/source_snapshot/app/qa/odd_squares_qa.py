from app.manim_engine.recipes.odd_squares import OddSquaresRecipe
def run_odd_squares_qa()->dict:
    evidence=[OddSquaresRecipe.stage_state(n) for n in range(1,5)]; checks={"total_cells":all(x["total_cells"]==x["stage"]**2 for x in evidence),"new_cells":all(x["new_cells"]==2*x["stage"]-1 for x in evidence),"side_length":all(x["side_length"]==x["stage"] for x in evidence),"displayed_equality":evidence[-1]["equality"]=="1 + 3 + 5 + 7 = 4²"}
    return {"status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"evidence":evidence}
