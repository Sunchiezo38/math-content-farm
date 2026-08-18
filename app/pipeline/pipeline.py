import json
import shutil
from pathlib import Path
import yaml

from app.captions.generator import generate_ass
from app.content.sample_content import sample_content
from app.editing.ffmpeg import extract_review_frames, final_command, probe, run
from app.manim_engine.renderer import render
from app.storyboard.builder import build_storyboard
from app.utils.paths import ROOT, JobPaths, create_job
from app.voice.elevenlabs_client import ElevenLabsVoiceClient


def _save(path: Path, model) -> None:
    path.write_text(model.model_dump_json(indent=2), encoding="utf-8")


def create(*, job_id=None, preview=False, no_voice=True, debug=False, content="sample") -> JobPaths:
    paths = create_job(job_id)
    if content == "missing_square":
        if not no_voice:
            raise ValueError("missing_square is a silent-first content item; use --no-voice")
        from app.content.missing_square import missing_square_content
        idea, script, director, storyboard = missing_square_content()
    else:
        idea, script, director = sample_content()
        storyboard = None
    voice = None
    if not no_voice:
        client = ElevenLabsVoiceClient()
        voice = client.generate_voice(" ".join(line.text for line in script.lines), paths.voice)
    storyboard = storyboard or build_storyboard(script, voice)
    _save(paths.idea, idea); _save(paths.script, script); _save(paths.director, director); _save(paths.storyboard, storyboard)
    alignment_payload = {
        "mode": "voice" if voice else "estimated",
        "duration": storyboard.duration,
        "alignment": voice.alignment if voice else [],
    }
    paths.alignment.write_text(json.dumps(alignment_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    scene_source = ROOT / "app" / "manim_engine" / ("missing_square_scene.py" if content == "missing_square" else "short_scene.py")
    shutil.copy2(scene_source, paths.scene)
    style = yaml.safe_load((ROOT / "config" / "style.yaml").read_text(encoding="utf-8"))
    mode = style["preview"] if preview else style["video"]
    scale = mode["width"] / style["video"]["width"]
    if content == "missing_square":
        paths.captions.write_text("", encoding="utf-8")
    else:
        generate_ass(storyboard, paths.captions, mode["width"], mode["height"], round(style["captions"]["font_size"] * scale), round(style["captions"]["bottom_margin"] * scale), style["captions"]["max_words"])
    render(scene_source, paths.raw_video, preview, debug, paths.storyboard, scene_name="MissingSquareShort" if content == "missing_square" else "MathShort")
    run(final_command(paths.raw_video, paths.captions, paths.final_video, paths.voice if voice else None, burn_captions=content != "missing_square"), paths.logs)
    extract_review_frames(paths.final_video, paths.review_frames, count=16 if content == "missing_square" else 10)
    info = probe(paths.final_video)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    expected = (mode["width"], mode["height"])
    if (video["width"], video["height"]) != expected:
        raise RuntimeError(f"wrong output dimensions: {video['width']}x{video['height']}, expected {expected}")
    return paths
