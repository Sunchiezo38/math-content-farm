import pytest

from app.manim_engine.recipes import get_recipe


def test_recipe_registry_resolves_odd_squares():
    recipe = get_recipe("odd_squares_v1")
    assert recipe.recipe_id == "odd_squares_v1"
    assert recipe.scene_name() == "OddSquaresShort"
    assert recipe.scene_file().name == "odd_squares_short.py"


def test_unknown_recipe_fails_clearly():
    with pytest.raises(KeyError, match="unknown recipe"):
        get_recipe("not-a-recipe")
