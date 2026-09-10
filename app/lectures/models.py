from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class BlockSpec:
    lesson_id: str
    block_id: str
    title: str
    narration_text: str
    target_min_seconds: float
    target_max_seconds: float
    input_state: str
    output_state: str
    scene_class: str

    def to_dict(self) -> dict:
        return asdict(self)


LA00_BLOCKS = {
    "LA00-01": BlockSpec(
        lesson_id="la00",
        block_id="LA00-01",
        title="Мир меняется одним правилом",
        narration_text=(
            "Представь, что у тебя есть одна маленькая инструкция. Она может повернуть "
            "фигуру в игре, сжать фотографию так, чтобы она почти не потеряла качества, "
            "найти скрытую структуру в данных и даже помочь нейросети распознать лицо. "
            "Звучит как набор несвязанных трюков. Но под капотом у них часто одна и та же "
            "математика — линейная алгебра."
        ),
        target_min_seconds=22.0,
        target_max_seconds=30.0,
        input_state="dark field with an infinite coordinate grid",
        output_state="matrix symbol becomes the transition to the next block",
        scene_class="LinearAlgebraIntroHook",
    )
}


def get_block(lesson_id: str, block_id: str) -> BlockSpec:
    if lesson_id != "la00" or block_id not in LA00_BLOCKS:
        raise ValueError(f"Unknown lesson block: {lesson_id}/{block_id}")
    return LA00_BLOCKS[block_id]


def block_dir(root: Path, spec: BlockSpec) -> Path:
    return root / "courses" / "linear_algebra" / spec.lesson_id / "blocks" / spec.block_id
