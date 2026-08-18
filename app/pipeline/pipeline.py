import json
import shutil
from pathlib import Path
import yaml

from app.captions.generator import generate_ass
from app.content.sample_content import sample_content
from app.content.reuleaux import reuleaux_content
from app.editing.ffmpeg import extract_review_frames, final_command, probe, run
from app.manim_engine.renderer import render
from app.storyboard.builder import build_storyboard
from app.storyboard.reuleaux import reuleaux_storyboard
from app.utils.paths import ROOT, JobPaths, create_job
from app.voice.elevenlabs_client import ElevenLabsVoiceClient


def _save(path: Path, model) -> None:
    path.write_text(model.model_dump_json(indent=2), encoding="utf-8")


def create(*, content="sample", job_id=None, preview=False, no_voice=True, debug=False) -> JobPaths:
    paths = create_job(job_id)
    if content == "reuleaux":
        if not no_voice:
            raise ValueError("reuleaux v0.1 is silent-only; pass --no-voice")
        idea, script, director = reuleaux_content()
        storyboard = reuleaux_storyboard()
        scene_source = ROOT / "app" / "manim_engine" / "scenes" / "reuleaux_short.py"
    elif content == "sample":
        idea, script, director = sample_content()
        storyboard = None
        scene_source = ROOT / "app" / "manim_engine" / "short_scene.py"
    else:
        raise ValueError(f"unknown content: {content}")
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
    shutil.copy2(scene_source, paths.scene)
    style = yaml.safe_load((ROOT / "config" / "style.yaml").read_text(encoding="utf-8"))
    mode = style["preview"] if preview else style["video"]
    scale = mode["width"] / style["video"]["width"]
    if content == "reuleaux":
        paths.captions.write_text("; silent-first short: no subtitle track\n", encoding="utf-8")
    else:
        generate_ass(storyboard, paths.captions, mode["width"], mode["height"], round(style["captions"]["font_size"] * scale), round(style["captions"]["bottom_margin"] * scale), style["captions"]["max_words"])
    render(scene_source, paths.raw_video, preview, debug, paths.storyboard, scene_name="ReuleauxShort" if content == "reuleaux" else "MathShort")
    run(final_command(paths.raw_video, paths.captions, paths.final_video, paths.voice if voice else None, burn_captions=content != "reuleaux"), paths.logs)
    extract_review_frames(paths.final_video, paths.review_frames)
    info = probe(paths.final_video)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    expected = (mode["width"], mode["height"])
    if (video["width"], video["height"]) != expected:
        raise RuntimeError(f"wrong output dimensions: {video['width']}x{video['height']}, expected {expected}")
    return paths
