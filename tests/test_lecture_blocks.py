from pathlib import Path

from app.lectures.models import block_dir, get_block


def test_la00_hook_has_an_independent_render_contract():
    block = get_block("la00", "LA00-01")

    assert block.target_min_seconds < block.target_max_seconds
    assert block.narration_text
    assert block.input_state
    assert block.output_state
    assert block.scene_class == "LinearAlgebraIntroHook"


def test_lesson_block_artifacts_are_scoped_to_the_block():
    block = get_block("la00", "LA00-01")

    assert block_dir(Path("workspace"), block) == Path(
        "workspace/courses/linear_algebra/la00/blocks/LA00-01"
    )
