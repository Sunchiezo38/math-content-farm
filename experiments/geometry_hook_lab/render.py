import argparse,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HOOKS={"circle_slices":("circle_slices.py","CircleSlicesHook"),"pythagorean":("pythagorean.py","PythagoreanHook"),"reuleaux":("reuleaux.py","ReuleauxHook")}
def render(name,preview=False,pass_id="final"):
    file,scene=HOOKS[name];out=ROOT/"jobs"/f"hooklab_{name}_{pass_id}";out.mkdir(parents=True,exist_ok=True)
    w,h,fps=(540,960,30) if preview else (1080,1920,60)
    subprocess.run(["python","-m","manim","-ql" if preview else "-qh","-r",f"{w},{h}","--fps",str(fps),"--media_dir",str(out/"media"),"-o","hook.mp4",str(Path(__file__).parent/file),scene],check=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--all",action="store_true");p.add_argument("--hook",choices=HOOKS);p.add_argument("--preview",action="store_true");p.add_argument("--pass-id",default="final");a=p.parse_args()
    for name in (HOOKS if a.all else [a.hook]):render(name,a.preview,a.pass_id)
if __name__=="__main__":main()
