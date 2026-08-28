from __future__ import annotations
import hashlib,json,subprocess
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageStat
from app.audio.mastering import duration
from app.content.schemas import StoryboardIR

SAMPLE_POSITIONS=(0,.10,.20,.35,.50,.65,.80,.95)

def _extract(video:Path,out:Path,t:float,width=270)->Path:
    out.parent.mkdir(parents=True,exist_ok=True)
    command=["ffmpeg","-y","-ss",f"{t:.3f}","-i",str(video),"-frames:v","1","-vf",f"scale={width}:-2",str(out)]
    subprocess.run(command,check=True,capture_output=True);return out

def _mad(a:Image.Image,b:Image.Image)->float:
    return float(ImageStat.Stat(ImageChops.difference(a.convert("L"),b.convert("L"))).mean[0])

def _sheet(frames:list[tuple[float,Path]],target:Path,columns=4)->None:
    opened=[Image.open(p).convert("RGB") for _,p in frames];w,h=opened[0].size;label_h=28;rows=(len(opened)+columns-1)//columns
    sheet=Image.new("RGB",(w*columns,(h+label_h)*rows),(7,9,13));draw=ImageDraw.Draw(sheet)
    for i,((stamp,_),frame) in enumerate(zip(frames,opened)):
        x=(i%columns)*w;y=(i//columns)*(h+label_h);sheet.paste(frame,(x,y));draw.text((x+8,y+h+6),f"{stamp:.2f}s",fill="white")
    target.parent.mkdir(parents=True,exist_ok=True);sheet.save(target,quality=92)

def _overlap(a,b): return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))

def run_rendered_visual_qa(video:Path,board:StoryboardIR,qa_dir:Path,render_dir:Path)->dict:
    total=duration(video);frame_dir=qa_dir/"rendered_frames";samples=[]
    for i,p in enumerate(SAMPLE_POSITIONS): samples.append((total*p,_extract(video,frame_dir/f"timeline_{i:02}.jpg",total*p)))
    images=[Image.open(p).convert("RGB") for _,p in samples];brightness=[sum(ImageStat.Stat(x.convert("L")).mean)/1 for x in images]
    hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for _,p in samples];timeline_diffs=[round(_mad(a,b),4) for a,b in zip(images,images[1:])]
    early=[(t,_extract(video,frame_dir/f"early_{i}.jpg",t)) for i,t in enumerate((.10,.35,.60,.85,1.10)) if t<total]
    early_diffs=[_mad(Image.open(a),Image.open(b)) for (_,a),(_,b) in zip(early,early[1:])];first_motion=max(early_diffs,default=0)
    cadence=[]
    for i in range(max(2,int(total*2))):
        t=min(total-.02,i*.5);cadence.append((t,_extract(video,frame_dir/f"motion_{i:03}.jpg",t,width=180)))
    cadence_diffs=[_mad(Image.open(a),Image.open(b)) for (_,a),(_,b) in zip(cadence,cadence[1:])]
    longest=0;run=0
    for value in cadence_diffs:
        if value<.18:run+=.5;longest=max(longest,run)
        else:run=0
    hero=next(e for e in board.entities if "semantic_bbox" in e.initial_properties and (e.primitive_type=="HeroGeometry" or "hero" in e.semantic_role));box=hero.initial_properties["semantic_bbox"]
    proof=images[4];w,h=proof.size;crop=proof.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h))).convert("RGB")
    foreground=sum(1 for px in crop.getdata() if max(abs(px[i]-v) for i,v in enumerate((7,9,13)))>18)/max(1,crop.width*crop.height)
    flagged=[];run_start=None
    for i,value in enumerate(cadence_diffs):
        if value<.18 and run_start is None:run_start=i*.5
        if value>=.18 and run_start is not None:
            if i*.5-run_start>.7:flagged.append({"start":run_start,"end":i*.5,"duration":i*.5-run_start})
            run_start=None
    if run_start is not None and len(cadence_diffs)*.5-run_start>.7:flagged.append({"start":run_start,"end":len(cadence_diffs)*.5,"duration":len(cadence_diffs)*.5-run_start})
    warning_intervals=[x for x in flagged if x["duration"]>1.5]
    motion={"status":"PASS","first_second_max_mad":round(first_motion,4),"timeline_pair_mad":timeline_diffs,"longest_near_static_seconds":longest,"static_detection_threshold_seconds":.7,"flagged_near_static_intervals":flagged,"maximum_allowed_static_seconds":2.2,"maximum_warning_intervals":1,"checks":{"first_second_motion":first_motion>.35,"no_accidental_long_static":longest<=2.2,"warning_interval_budget":len(warning_intervals)<=1,"timeline_distinct":len(set(hashes))>=6}}
    if not all(motion["checks"].values()):motion["status"]="FAIL"
    declarative=hero.primitive_type!="HeroGeometry";occupancy={"status":"PASS","sample_brightness":[round(x,3) for x in brightness],"hero_bbox":box,"hero_width_fraction":round(box[2]-box[0],3),"hero_foreground_fraction":round(foreground,4),"checks":{"no_black_frames":min(brightness)>2.0,"hero_width_reasonable":.45<=box[2]-box[0]<=.65,"hero_content_present":foreground>(.01 if declarative else .08),"distinct_frames":len(set(hashes))>=6}}
    if not all(occupancy["checks"].values()):occupancy["status"]="FAIL"
    semantic={e.entity_id:e.initial_properties["semantic_bbox"] for e in board.entities if "semantic_bbox" in e.initial_properties};safe=board.safe_area
    inside={k:(v[0]>=safe["left"] and v[1]>=safe["top"] and v[2]<=safe["right"] and v[3]<=safe["bottom"] and v[2]>v[0] and v[3]>v[1]) for k,v in semantic.items()}
    title=semantic.get("hook_title",semantic.get("label"));equation=semantic.get("equation",semantic.get("final_equation"));hero_box=semantic[hero.entity_id]
    layout_checks={"required_boxes_present":bool(title and equation and hero_box),"inside_safe_area":all(inside.values()),"hero_not_small":hero_box[2]-hero_box[0]>=.45,"title_clear_of_hero":not title or _overlap(title,hero_box)==0,"equation_clear_of_hero":not equation or _overlap(equation,hero_box)==0,"no_zero_size":all(v[2]>v[0] and v[3]>v[1] for v in semantic.values())}
    layout={"status":"PASS" if all(layout_checks.values()) else "FAIL","safe_area":safe,"semantic_bounds":semantic,"inside_safe_area":inside,"checks":layout_checks}
    for name,payload in (("visual_motion_metrics.json",motion),("frame_occupancy_metrics.json",occupancy),("layout_metrics.json",layout)):(qa_dir/name).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    _sheet(samples,render_dir/"contact_sheet.jpg")
    motion_samples=cadence[::max(1,len(cadence)//12)][:12];_sheet(motion_samples,render_dir/"motion_strip.jpg",columns=6)
    Image.open(samples[2][1]).save(render_dir/"poster.jpg",quality=94)
    return {"status":"PASS" if motion["status"]==occupancy["status"]==layout["status"]=="PASS" else "FAIL","motion":motion["status"],"occupancy":occupancy["status"],"layout":layout["status"]}
