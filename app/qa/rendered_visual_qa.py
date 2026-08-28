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
def _measured_bounds(image,background=(7,9,13),threshold=24):
    rgb=image.convert("RGB");w,h=rgb.size;points=[]
    for y in range(2,h-2):
        for x in range(2,w-2):
            px=rgb.getpixel((x,y))
            if max(abs(px[i]-background[i]) for i in range(3))>threshold:points.append((x,y))
    if len(points)<20:return None
    xs=[p[0] for p in points];ys=[p[1] for p in points];box=[min(xs)/w,min(ys)/h,(max(xs)+1)/w,(max(ys)+1)/h]
    return {"bbox":[round(v,4) for v in box],"measured_width_fraction":round(box[2]-box[0],4),"measured_height_fraction":round(box[3]-box[1],4),"measured_area_fraction":round((box[2]-box[0])*(box[3]-box[1]),4),"centroid":[round((box[0]+box[2])/2,4),round((box[1]+box[3])/2,4)],"foreground_pixel_fraction":round(len(points)/(w*h),4)}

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
    measurements=[_measured_bounds(x) for x in images];proof_measurements=[x for x in measurements[2:6] if x];measured_widths=[x["measured_width_fraction"] for x in proof_measurements];median_width=sorted(measured_widths)[len(measured_widths)//2] if measured_widths else 0;declarative=hero.primitive_type!="HeroGeometry";occupancy={"status":"PASS","measurement_source":"pixel_foreground_difference","sample_brightness":[round(x,3) for x in brightness],"intended_hero_bbox":box,"measured_proof_width_fraction":round(median_width,4),"hero_foreground_fraction":round(foreground,4),"per_sample":measurements,"checks":{"no_black_frames":min(brightness)>2.0,"measured_hero_not_tiny":median_width>=.35,"measured_majority_mobile_scale":sum(x>=.35 for x in measured_widths)>=max(1,len(measured_widths)//2),"hero_content_present":foreground>(.01 if declarative else .08),"distinct_frames":len(set(hashes))>=6}}
    if not all(occupancy["checks"].values()):occupancy["status"]="FAIL"
    semantic={e.entity_id:e.initial_properties["semantic_bbox"] for e in board.entities if "semantic_bbox" in e.initial_properties};safe=board.safe_area
    inside={k:(v[0]>=safe["left"] and v[1]>=safe["top"] and v[2]<=safe["right"] and v[3]<=safe["bottom"] and v[2]>v[0] and v[3]>v[1]) for k,v in semantic.items()}
    title=semantic.get("hook_title",semantic.get("label"));equation=semantic.get("equation",semantic.get("final_equation",semantic.get("formula")));hero_box=semantic[hero.entity_id]
    intended_width=hero_box[2]-hero_box[0];layout_checks={"required_boxes_present":bool(equation and hero_box),"inside_safe_area":all(inside.values()),"measured_hero_not_small":median_width>=.35,"intended_measured_width_consistent":abs(intended_width-median_width)<=.3,"title_clear_of_hero":not title or _overlap(title,hero_box)==0,"equation_clear_of_hero":not equation or _overlap(equation,hero_box)==0,"no_zero_size":all(v[2]>v[0] and v[3]>v[1] for v in semantic.values())}
    layout={"status":"PASS" if all(layout_checks.values()) else "FAIL","safe_area":safe,"intended_bounds":semantic,"measured_rendered_bounds":measurements,"intended_hero_width":round(intended_width,4),"measured_proof_width":round(median_width,4),"inside_safe_area":inside,"checks":layout_checks}
    labels=[e for e in board.entities if e.primitive_type in {"TEXT","MATH_TEXT","MathLabel"}];mobile_checks={"minimum_label_font_size":all((e.initial_properties.get("font_size") or 36)>=32 for e in labels),"minimum_stroke_width":all((e.initial_properties.get("stroke_width") or 3)>=2 for e in board.entities),"equation_rendered_height":any(x and x["measured_height_fraction"]>=.08 for x in measurements[4:]),"object_scale":median_width>=.35,"no_persistent_tiny_detail":sum(x<.35 for x in measured_widths)<=len(measured_widths)//2};mobile={"status":"PASS" if all(mobile_checks.values()) else "FAIL","thresholds":{"font_size":32,"stroke_width":2,"hero_width":.35},"checks":mobile_checks}
    measured={"status":"PASS" if median_width>=.35 else "FAIL","background":[7,9,13],"threshold":24,"samples":measurements,"proof_median_width_fraction":round(median_width,4)}
    for name,payload in (("visual_motion_metrics.json",motion),("frame_occupancy_metrics.json",occupancy),("measured_render_bounds.json",measured),("layout_metrics.json",layout),("mobile_legibility.json",mobile)):(qa_dir/name).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    _sheet(samples,render_dir/"contact_sheet.jpg")
    motion_samples=cadence[::max(1,len(cadence)//12)][:12];_sheet(motion_samples,render_dir/"motion_strip.jpg",columns=6)
    Image.open(samples[2][1]).save(render_dir/"poster.jpg",quality=94)
    return {"status":"PASS" if motion["status"]==occupancy["status"]==layout["status"]==mobile["status"]=="PASS" else "FAIL","motion":motion["status"],"occupancy":occupancy["status"],"layout":layout["status"],"mobile":mobile["status"]}
