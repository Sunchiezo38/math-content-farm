from dataclasses import dataclass
from app.content.schemas import ScriptPlan

@dataclass(frozen=True)
class ChunkTiming:
    chunk_id: str
    start: float
    end: float
    duration: float
    gap_after: float

def resolve_timing(script: ScriptPlan, durations: dict[str, float], lead: float = .15) -> list[ChunkTiming]:
    cursor = lead
    result = []
    for beat in script.beats:
        if beat.beat_id not in durations or durations[beat.beat_id] <= 0:
            raise ValueError(f"missing positive duration for {beat.beat_id}")
        duration = durations[beat.beat_id]
        result.append(ChunkTiming(beat.beat_id, cursor, cursor + duration, duration, beat.optional_pause_after_seconds))
        cursor += duration + beat.optional_pause_after_seconds
    return result
