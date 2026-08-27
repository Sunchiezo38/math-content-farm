from __future__ import annotations
import json,re
from pathlib import Path
from PIL import Image,ImageChops,ImageStat,ImageDraw
from app.creative.director import redundancy_score,semantic_event_timeline

def _mad(a:Path,b:Path)->float:return float(ImageStat.Stat(ImageChops.difference(Image.open(a).convert("L"),Image.open(b).convert("L"))).mean[0])
def run_creative_qa(plan,script,board,trace,visual_metrics:dict,frame_dir:Path,output:Path,render_dir:Path)->dict:
    beat_times={b.beat_id:(b.start_seconds,b.end_seconds) for b in board.beats};events=semantic_event_timeline(plan,beat_times);duration=max(x[1] for x in beat_times.values());camera=[c for b in plan.beats for c in b.camera_actions]
    formulas={x.formula_id:x for x in plan.formula_policy};formula_violations=[x.formula_id for x in formulas.values() if x.first_visible_time<x.explanation_time-.01 and not x.visual_precondition]
    redundancies=[]
    for beat,creative in zip(script.beats,plan.beats):
        screen=" ".join(e.params.get("screen_text","") for e in creative.visual_events)
        if len(screen)>8 and redundancy_score(beat.narration_text,screen)>.72:redundancies.append(beat.beat_id)
    trace_ids={x.get("event_id") for x in trace["actions"] if x.get("event_id")};missing=[e["event_id"] for e in events if e["event_id"] not in trace_ids]
    cadence=sorted(frame_dir.glob("motion_*.jpg"));payoff_diff=_mad(cadence[len(cadence)//2],cadence[-2]) if len(cadence)>3 else 0;proof_diff=_mad(cadence[len(cadence)//3],cadence[2*len(cadence)//3]) if len(cadence)>3 else 0;hook_diff=_mad(cadence[1],cadence[len(cadence)//2]) if len(cadence)>3 else 0
    importance=sorted(events,key=lambda x:(-x["importance"],x["time"]));strongest=min((x["time"] for x in importance[:2]),default=99);static=visual_metrics.get("flagged_near_static_intervals",[]);unjustified=[x for x in static if x["duration"]>1.5]
    scales=[e.params.get("scale",1) for b in plan.beats for e in b.visual_events if "scale" in e.params];compositions=sum(e["event_type"] in {"POSITION_CHANGE","SCALE_CHANGE","DECOMPOSITION","ASSEMBLY","COMPARISON_SWITCH"} for e in events)
    checks={"first_event":bool(events) and events[0]["time"]<.8,"strong_event_early":strongest<5,"static_hard_limit":not any(x["duration"]>2.2 for x in static),"static_warning_budget":len(unjustified)<=1,"event_density":len(events)/duration>=1/3,"formula_timing":not formula_violations,"trace_complete":not missing,"payoff_distinct":payoff_diff>1.0,"silent_comprehensibility":all(any(e.must_be_visible_without_audio for e in b.visual_events) for b in plan.beats)}
    payload={"status":"PASS" if all(checks.values()) else "FAIL","policy":plan.global_rules,"checks":checks,"meaningful_event_count":len(events),"meaningful_events_per_second":round(len(events)/duration,3),"first_meaningful_event_time":round(events[0]["time"],3),"strongest_event_time":round(strongest,3),"max_static_interval":max((x["duration"] for x in static),default=0),"static_intervals":static,"camera_action_count":len(camera),"hero_scale_variation":round(max(scales)-min(scales),3) if scales else 0,"composition_change_count":compositions,"formula_first_violations":formula_violations,"narration_screen_redundancy_flags":redundancies,"payoff_frame_difference":round(payoff_diff,3),"proof_frame_difference":round(proof_diff,3),"hook_to_proof_visual_change":round(hook_diff,3),"silent_comprehensibility_checks":checks["silent_comprehensibility"],"missing_trace_events":missing,"semantic_event_timeline":events}
    output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    frames=[];trace_rows=[]
    for event in events:
        frame_index=min(len(cadence)-1,max(0,round(event["time"]/.5)));frame=cadence[frame_index];frames.append((event,frame))
        matching=[x for x in trace["actions"] if x.get("event_id")==event["event_id"]]
        trace_rows.append({"script_beat_id":event["beat_id"],"creative_beat_id":event["beat_id"],"creative_event":event,"storyboard_actions":matching,"rendered_frame":str(frame),"trace_complete":bool(matching)})
    if frames:
        opened=[Image.open(p).convert("RGB") for _,p in frames];w,h=opened[0].size;cols=4;label=45;rows=(len(opened)+cols-1)//cols;sheet=Image.new("RGB",(w*cols,(h+label)*rows),(7,9,13));draw=ImageDraw.Draw(sheet)
        for i,((event,_),frame) in enumerate(zip(frames,opened)):
            x=i%cols*w;y=i//cols*(h+label);sheet.paste(frame,(x,y));draw.text((x+5,y+h+4),f'{event["time"]:.1f}s {event["event_id"]}',fill="white")
        sheet.save(render_dir/"creative_event_strip.jpg",quality=92)
    (output.parent/"creative_direction_trace.json").write_text(json.dumps({"status":"PASS" if all(x["trace_complete"] for x in trace_rows) else "FAIL","mappings":trace_rows},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return payload
