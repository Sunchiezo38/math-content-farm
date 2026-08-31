import json
from pathlib import Path
from app.director.contracts import DeclarativeSceneSpec
DATA=Path(__file__).resolve().parents[2]/"content/benchmark/content_director_v1/scene_specs.json"

def load_scene_specs():
    payload=json.loads(DATA.read_text(encoding="utf-8"))
    return {x["scene_spec_id"]:DeclarativeSceneSpec.model_validate(x) for x in payload["scene_specs"]}

def scene_spec_for(entry):
    spec_id=entry.get("declarative_scene_spec_id")
    return load_scene_specs().get(spec_id) if spec_id else None
