from app.models import Animation, Script, Storyboard, StoryboardScene, VoiceResult


def build_storyboard(script: Script, voice: VoiceResult | None = None) -> Storyboard:
    specs = [
        ("hook", "comparison", ["0.999...", "1", "gap"], "camera_zoom", "high"),
        ("challenge", "question", ["?"], "camera_zoom", "high"),
        ("algebra_a", "equation", ["x = 0.999...", "10x = 9.999..."], "static", "high"),
        ("algebra_b", "equation", ["9x = 9", "x = 1"], "static", "high"),
        ("payoff", "number_line", ["0.999... = 1"], "camera_reset", "critical"),
    ]
    durations = _scene_durations(script, voice)
    scenes, start = [], 0.0
    for line, spec, duration in zip(script.lines, specs, durations):
        scene_id, visual, objects, camera, importance = spec
        scenes.append(StoryboardScene(id=scene_id, start_time=start, duration=duration, voice_text=line.text, visual_type=visual, objects=objects, animations=[Animation(component=visual)], camera=camera, caption=line.text, importance=importance))
        start += duration
    return Storyboard(scenes=scenes)


def _scene_durations(script: Script, voice: VoiceResult | None) -> list[float]:
    if not voice:
        return [line.estimated_duration for line in script.lines]
    if voice.alignment:
        alignment = voice.alignment[0]
        starts = alignment.get("character_start_times_seconds", [])
        ends = alignment.get("character_end_times_seconds", [])
        characters = alignment.get("characters", [])
        if len(starts) == len(ends) == len(characters):
            text = " ".join(line.text for line in script.lines)
            if "".join(characters) == text:
                durations, offset = [], 0
                for line in script.lines:
                    last = offset + len(line.text) - 1
                    durations.append(max(0.35, float(ends[last]) - float(starts[offset])))
                    offset = last + 2
                scale = voice.total_duration / sum(durations)
                scaled = [duration * scale for duration in durations]
                scaled[-1] += 1.2
                return scaled
    total_weight = sum(len(line.text) for line in script.lines)
    durations = [voice.total_duration * len(line.text) / total_weight for line in script.lines]
    durations[-1] += 1.2
    return durations
