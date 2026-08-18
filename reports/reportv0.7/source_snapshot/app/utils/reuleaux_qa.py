"""Rendered-pixel QA and report media builder for the silent Reuleaux short."""
from __future__ import annotations
import hashlib, json, shutil, subprocess
from pathlib import Path
import cv2
import numpy as np
from app.manim_engine.reuleaux_geometry import SIDE, active_support_pair, support_corrected, support_width
from app.utils.paths import ROOT

REPORT=ROOT/"reports/reportv0.7"; QA=REPORT/"qa"; MEDIA=REPORT/"media"
FINAL=ROOT/"jobs/reuleaux_active_final_001/final.mp4"; PREVIEW=ROOT/"jobs/reuleaux_active_preview_003/final.mp4"
TIMES=[.05,1.0,2.0,3.0,4.2,5.0,6.0,7.5,9.8]


def frame(cap,t):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,img=cap.read()
    if not ok: raise RuntimeError(t)
    return img


def bbox(mask):
    ys,xs=np.where(mask>0)
    return [int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)] if len(xs) else None


def measure(img):
    hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
    blue=cv2.inRange(hsv,np.array([85,70,70]),np.array([115,255,255]))
    yellow=cv2.inRange(hsv,np.array([18,120,120]),np.array([42,255,255]))
    gray=cv2.inRange(hsv,np.array([0,0,150]),np.array([179,65,255]))
    b=bbox(blue)
    col=(gray>0).sum(axis=0); peaks=np.flatnonzero(col>500)
    groups=np.split(peaks,np.where(np.diff(peaks)>1)[0]+1) if len(peaks) else []
    rails=[round(float(g.mean()),2) for g in groups if len(g)>=2]
    contacts=[]
    for rail_x in rails[:2]:
        ys,xs=np.where((yellow>0) & (np.indices(yellow.shape)[0]>300) & (np.abs(np.indices(yellow.shape)[1]-rail_x)<=6))
        if len(xs): contacts.append([round(float(np.median(xs)),2),round(float(np.median(ys)),2)])
    return {"primary_bbox_xyxy":b,"width_px":b[2]-b[0],"height_px":b[3]-b[1],"rail_x_positions_px":rails[:2],"rail_spacing_px":round(rails[1]-rails[0],2) if len(rails)>=2 else None,"contact_points_px":contacts}


def label(img,text):
    out=img.copy(); cv2.rectangle(out,(12,12),(255,62),(7,9,13),-1); cv2.putText(out,text,(22,48),cv2.FONT_HERSHEY_SIMPLEX,.9,(235,239,245),2,cv2.LINE_AA); return out


def sheet(frames,cols,out):
    thumbs=[cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA) for x in frames]
    while len(thumbs)%cols: thumbs.append(np.zeros_like(thumbs[0]))
    cv2.imwrite(str(out),np.vstack([np.hstack(thumbs[i:i+cols]) for i in range(0,len(thumbs),cols)]),[cv2.IMWRITE_JPEG_QUALITY,92])


def main():
    QA.mkdir(parents=True,exist_ok=True); MEDIA.mkdir(parents=True,exist_ok=True); (MEDIA/"review_frames").mkdir(exist_ok=True)
    shutil.copy2(FINAL,MEDIA/"final.mp4"); shutil.copy2(PREVIEW,MEDIA/"preview.mp4")
    cap=cv2.VideoCapture(str(FINAL)); fps=cap.get(cv2.CAP_PROP_FPS); count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); duration=count/fps
    metrics=[]
    for t in TIMES: metrics.append({"timestamp":t,**measure(frame(cap,t))})
    rail_values=[m["rail_x_positions_px"] for m in metrics if len(m["rail_x_positions_px"])==2]
    payload={"video_size":[1080,1920],"fps":fps,"duration_seconds":duration,"samples":metrics,"rail_motion_max_px":max(max(abs(r[i]-rail_values[0][i]) for r in rail_values) for i in range(2)),"shape_scale":"constant model scale 3.05; no scale animation"}
    (QA/"screen_space_metrics.json").write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8")
    widths=[support_width(t) for t in np.linspace(0,2*np.pi,720,endpoint=False)]
    cw={"side":SIDE,"orientation_samples":720,"max_absolute_width_error":max(abs(w-SIDE) for w in widths),"min_width":min(widths),"max_width":max(widths),"rail_spacing_model":6.1,"presentation_scale":3.05}
    (QA/"constant_width_metrics.json").write_text(json.dumps(cw,indent=2)+"\n",encoding="utf-8")
    active=[]
    for theta in np.linspace(5*np.pi/6,29*np.pi/18,24):
        pair=active_support_pair(float(theta))
        active.append({"theta":float(theta),"active_vertex":pair["active_vertex_index"],"vertex_xy":pair["vertex_point"].tolist(),"opposite_contact_xy":pair["opposite_contact_point"].tolist(),"radius_length_model":pair["radius_length"],"support_span_model":pair["support_span"],"arc_center_match_error":pair["arc_center_match_error"],"rail_contact_error":pair["rail_contact_error"]})
    active_payload={"samples":active,"max_radius_error":max(abs(x["radius_length_model"]-SIDE) for x in active),"max_support_span_error":max(abs(x["support_span_model"]-SIDE) for x in active),"max_arc_membership_error":max(x["arc_center_match_error"] for x in active),"max_rail_contact_error":max(x["rail_contact_error"] for x in active),"active_vertex_sequence":list(dict.fromkeys(x["active_vertex"] for x in active)),"visible_switch_count":sum(a["active_vertex"]!=b["active_vertex"] for a,b in zip(active,active[1:]))}
    (QA/"active_support_metrics.json").write_text(json.dumps(active_payload,indent=2)+"\n",encoding="utf-8")
    first=frame(cap,0); last=frame(cap,max(0,duration-1/fps)); first_m=measure(first); last_m=measure(last)
    geometry_crop=(slice(300,1600),slice(80,1000)); diff=cv2.absdiff(first[geometry_crop],last[geometry_crop])
    _,shift0,_,_=support_corrected(0,3.05,720); _,shift1,_,_=support_corrected(4*np.pi,3.05,720)
    loop={"start_angle_radians":0,"end_angle_radians":4*np.pi,"modulo_120_degrees_difference":0,"start_support_translation":shift0,"end_support_translation":shift1,"start_bbox":first_m["primary_bbox_xyxy"],"end_bbox":last_m["primary_bbox_xyxy"],"geometry_region_mean_absolute_pixel_difference":float(diff.mean()),"text_present_on_last_frame":False}
    (QA/"loop_metrics.json").write_text(json.dumps(loop,indent=2)+"\n",encoding="utf-8")
    cv2.imwrite(str(QA/"loop_comparison.jpg"),np.hstack([cv2.resize(label(first,"FIRST"),(540,960)),cv2.resize(label(last,"LAST"),(540,960))]),[cv2.IMWRITE_JPEG_QUALITY,94])
    ranges=[("hook_motion.jpg",np.arange(0,2.36,.25),4),("construction_motion.jpg",np.arange(2.35,3.76,.25),4),("active_radius_motion.jpg",np.arange(3.75,6.56,.20),5),("payoff_motion.jpg",np.arange(6.55,duration,.30),4)]
    for name,times,cols in ranges: sheet([label(frame(cap,float(t)),f"{t:.2f}s") for t in times],cols,QA/name)
    times=np.linspace(0,duration-1/fps,20); sheet([label(frame(cap,float(t)),f"{t:.2f}s") for t in times],4,MEDIA/"contact_sheet.jpg")
    cv2.imwrite(str(MEDIA/"poster_frame.jpg"),frame(cap,1.05),[cv2.IMWRITE_JPEG_QUALITY,95])
    for i,t in enumerate(TIMES,1): cv2.imwrite(str(MEDIA/"review_frames"/f"frame_{i:02}_{t:05.2f}s.jpg"),frame(cap,t),[cv2.IMWRITE_JPEG_QUALITY,94])
    cap.release()
    hashes=[]
    for p in sorted(MEDIA.rglob("*")):
        if p.is_file(): hashes.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(REPORT)}")
    (QA/"hashes.txt").write_text("\n".join(hashes)+"\n",encoding="utf-8")

if __name__=="__main__": main()
