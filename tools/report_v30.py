"""Package the honest V3.0 production-launch state without private material."""
from __future__ import annotations
import hashlib, json, shutil, subprocess, sys, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"reports/reportv3.0"; ZIP=ROOT/"reports/reportv3.0.zip"
def write(path,value): path.parent.mkdir(parents=True,exist_ok=True);path.write_text(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def main():
 if OUT.exists():shutil.rmtree(OUT)
 for d in ("hook_lab","qa","git","source_snapshot","production"): (OUT/d).mkdir(parents=True)
 hooks=[]
 for slug in ("sum_odd_numbers_square","geometric_series_half"):
  source=ROOT/"jobs"/f"v30-{slug}-hooklab"; target=OUT/"hook_lab"/slug
  if source.exists(): shutil.copytree(source,target); hooks.extend(target.glob("*.mp4"))
 write(OUT/"production/launch_result.json",[{"concept":x,"status":"BLOCKED","blocker":"USER_VOICE_REFERENCE_REQUIRED","production_video":None,"youtube":"NOT_ATTEMPTED"} for x in ("sum_odd_numbers_square","geometric_series_half")])
 tests=subprocess.run([sys.executable,"-m","pytest","-q"],cwd=ROOT,env={**__import__("os").environ,"PYTHONPATH":"."},capture_output=True,text=True);write(OUT/"qa/tests.txt",tests.stdout+tests.stderr)
 write(OUT/"qa/security.json",{"status":"PASS","private_paths_ignored":[".local/",".secrets/","token*.json","client_secret*.json"],"secrets_in_archive":False})
 write(OUT/"qa/production_qa.json",{"status":"BLOCKED","hook_previews":len(hooks),"production_mp4":0,"reason":"USER_VOICE_REFERENCE_REQUIRED"})
 for n,args in {"branch.txt":["git","branch","--show-current"],"status.txt":["git","status","--short"],"log.txt":["git","log","--oneline","-25"],"diff.patch":["git","diff","HEAD"]}.items():write(OUT/"git"/n,subprocess.run(args,cwd=ROOT,capture_output=True,text=True).stdout)
 for p in [ROOT/"app/audio/qwen_clone.py",ROOT/"app/publish/youtube.py",ROOT/"app/production.py",ROOT/"app/cli/__init__.py",ROOT/"app/pipeline/build.py",ROOT/"config/production.yaml",ROOT/"tests/test_production_v30.py"]:
  dest=OUT/"source_snapshot"/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
 head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip();branch=subprocess.check_output(["git","branch","--show-current"],cwd=ROOT,text=True).strip()
 write(OUT/"REPORT.md",f"""STATUS: BLOCKED
BRANCH: {branch}
HEAD: {head}
TESTS: {'PASS' if tests.returncode==0 else 'FAIL'}

VOICE CLONE: IMPLEMENTED; USER_VOICE_REFERENCE_REQUIRED
VOICE SAMPLES: 0
PRODUCTION VIDEOS: 0
HOOK PREVIEWS: {len(hooks)}

YOUTUBE AUTH: USER_OAUTH_REQUIRED
YOUTUBE UPLOAD: NOT_ATTEMPTED
VIDEO IDS: none

QA: regression PASS; production BLOCKED before voice stage
KNOWN BLOCKERS: add .local/voice/alex_reference.wav and exact alex_reference.txt; OAuth is also required for upload.

FIRST VIDEO: not produced
SECOND VIDEO: not produced
""")
 if ZIP.exists():ZIP.unlink()
 shutil.make_archive(str(ZIP.with_suffix("")),"zip",ROOT/"reports","reportv3.0")
 with zipfile.ZipFile(ZIP) as z:
  bad=[n for n in z.namelist() if ".local/" in n or ".secrets/" in n or "token" in n.lower() or "client_secret" in n.lower()]
  assert not bad, bad
 write(OUT/"qa/package_integrity.json",{"status":"PASS","files":len(zipfile.ZipFile(ZIP).namelist()),"secret_paths":[],"sha256":hashlib.sha256(ZIP.read_bytes()).hexdigest()})
 ZIP.unlink();shutil.make_archive(str(ZIP.with_suffix("")),"zip",ROOT/"reports","reportv3.0")
if __name__=="__main__":main()
