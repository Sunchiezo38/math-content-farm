from __future__ import annotations
import hashlib,json,platform,subprocess
from datetime import datetime,timezone
from pathlib import Path

def sha256_file(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def artifact_hashes(root:Path)->dict:
    return {p.relative_to(root).as_posix():sha256_file(p) for p in sorted(root.rglob("*")) if p.is_file()}
def git_value(*args): return subprocess.run(["git",*args],check=True,capture_output=True,text=True).stdout.strip()
def base_manifest(run_id,concept,hook,script,board,tts):
    return {"run_id":run_id,"created_at":datetime.now(timezone.utc).isoformat(),"git_sha":git_value("rev-parse","HEAD"),"git_branch":git_value("branch","--show-current"),"dirty_worktree":bool(git_value("status","--porcelain")),"python_version":platform.python_version(),"concept":{"id":concept.concept_id,"hash":concept.canonical_hash()},"hook":{"id":hook.hook_id,"hash":hook.canonical_hash()},"script":{"id":script.script_id,"hash":script.canonical_hash()},"storyboard":{"id":board.storyboard_id,"hash":board.canonical_hash()},"recipe_id":board.recipe_id,"seed":concept.seed,"tts":tts}
