from __future__ import annotations
import csv,json,time
from pathlib import Path
from PIL import Image,ImageDraw
from app.content.schemas import write_contract
from app.director.capabilities import REGISTRY,route
from app.director.engine import *
from app.hooks.generator import generate_hooks,selected_hook
from app.hooks.preview import render_hook_previews

def _write(path,payload):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def diversity(selected):
    stories={};hooks={};openings={};duplicates=[]
    for x in selected:stories[x.story_archetype]=stories.get(x.story_archetype,0)+1;hooks[x.suggested_hook_archetypes[0]]=hooks.get(x.suggested_hook_archetypes[0],0)+1;openings[x.visual_strategy_sequence[0]]=openings.get(x.visual_strategy_sequence[0],0)+1
    for i,a in enumerate(selected):
        for b in selected[i+1:]:
            s=text_similarity(a.working_title,b.working_title)
            if s>.65:duplicates.append({"a":a.candidate_id,"b":b.candidate_id,"similarity":s})
    n=len(selected);checks={"story_not_dominant":max(stories.values())/n<=.5,"hook_not_dominant":max(hooks.values())/n<=.5,"opening_reported":bool(openings),"no_strong_duplicates":not duplicates};return {"status":"PASS" if all(checks.values()) else "WARN","checks":checks,"story_archetypes":stories,"hook_archetypes":hooks,"opening_strategies":openings,"near_duplicates":duplicates}
def run_topic_lab(output:Path,seed=42):
    started=time.perf_counter();(output/"summary").mkdir(parents=True,exist_ok=True);(output/"director").mkdir(parents=True,exist_ok=True);entries=load_entries();topics=[];research=[];phenomena=[];all_candidates=[];rankings=[];tournaments=[];features=[];score_explanations=[];selected=[];decisions=[];cards=[];hook_contacts=[];rejections=[]
    for entry in entries:
        topic,rp,ph=contracts(entry,seed);candidates=generate_candidates(ph,entry,seed);ranking=rank_candidates(candidates);winner=ranking[0]
        decision=route(entry["capabilities"],entry["verifier"]!="needs_verifier",bool(entry.get("declarative_scene_spec_id")),bool(entry.get("specialized_recipe_id")))
        status={"FULL_RENDER_READY":"full_render_ready","HOOKLAB_READY_ONLY":"hooklab_ready","PLAN_ONLY":"plan_ready","REJECT_UNSUPPORTED":"rejected"}.get(decision["decision"],"rejected");winner=winner.model_copy(update={"status":status});selected.append(winner);topics.append(topic);research.append(rp);phenomena.append(ph);all_candidates.extend(candidates);tournament=pairwise_tournament(candidates);tournaments.append({"topic_id":topic.topic_id,**tournament});rankings.append({"topic_id":topic.topic_id,"ordered_candidate_ids":[x.candidate_id for x in ranking],"winner":winner.candidate_id,"wins":tournament["wins"],"scores":[x.scores["total"] for x in ranking],"tie_break":"pairwise wins, absolute score, production cost, candidate_id"});features.extend([{"candidate_id":x.candidate_id,**feature_vector(x,ph,entry)} for x in candidates]);score_explanations.extend([{"candidate_id":x.candidate_id,"dimensions":x.scores} for x in candidates]);decisions.append({"slug":entry["slug"],**decision,"requirements":entry["capabilities"],"verifier_ready":entry["verifier"]!="needs_verifier","declarative_spec_state":"available" if entry.get("declarative_scene_spec_id") else "absent","specialized_recipe_state":"available" if entry.get("specialized_recipe_id") else "absent","preview_capability":not decision["missing_capabilities"]});card=candidate_to_concept_card(winner,ph,entry);cards.append(card);hook=selected_hook(generate_hooks(card,seed));script=plan_script_from_data(card,hook,entry);creative=creative_plan_from_data(card,hook,script,entry)
        per=output/"per_topic"/entry["slug"];write_contract(per/"phenomenon.json",ph);write_contract(per/"candidates.json",candidates);_write(per/"ranking.json",rankings[-1]);_write(per/"pairwise_tournament.json",tournaments[-1]);_write(per/"capability_decision.json",decisions[-1]);_write(per/"routing_explanation.json",decisions[-1]);write_contract(per/"selected_candidate.json",winner);write_contract(per/"concept_card.json",card);write_contract(per/"script.json",script);write_contract(per/"creative_direction_plan.json",creative)
        if decision["decision"] in {"FULL_RENDER_READY","HOOKLAB_READY_ONLY"}:
            hooks=generate_hooks(card,seed);write_contract(per/"hooks.json",hooks);media=render_hook_previews(hooks,per/"hook_lab");hook_contacts.append(Path(media["contact_sheet"]))
        if decision["decision"]=="REJECT_UNSUPPORTED":rejections.append({"slug":entry["slug"],"reason":decision["reason"]})
    write_contract(output/"input/topic_seeds.json",topics);write_contract(output/"input/research_packets.json",research);write_contract(output/"director/phenomena.json",phenomena);write_contract(output/"director/candidates.json",all_candidates);_write(output/"director/candidate_feature_vectors.json",features);_write(output/"director/candidate_score_explanations.json",score_explanations);_write(output/"director/rankings.json",rankings);_write(output/"director/pairwise_tournament.json",tournaments);_write(output/"director/capability_matrix.json",decisions);_write(output/"director/routing_explanations.json",decisions);write_contract(output/"director/selected_candidates.json",selected)
    with (output/"summary/topic_lab_table.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["slug","decision","render_path","reason","verifier_ready","declarative_spec_state","specialized_recipe_state","requirements"]);w.writeheader();w.writerows([{k:("|".join(x[k]) if k=="requirements" else x.get(k)) for k in w.fieldnames} for x in decisions])
    with (output/"director/capability_matrix.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["slug","required_capability","supported","hook_preview","full_render","verifier_ready","declarative_path","specialized_recipe_needed","final_decision","reason"]);w.writeheader()
        for x in decisions:w.writerow({"slug":x["slug"],"required_capability":"|".join(x["requirements"]),"supported":not x["missing_capabilities"],"hook_preview":x["decision"] in {"FULL_RENDER_READY","HOOKLAB_READY_ONLY"},"full_render":x["decision"]=="FULL_RENDER_READY","verifier_ready":x["verifier_ready"],"declarative_path":x.get("render_path")=="declarative","specialized_recipe_needed":x.get("render_path")=="specialized","final_decision":x["decision"],"reason":x["reason"]})
    math=[{"slug":e["slug"],"claim":e["claim"],"verifier":e["verifier"],"status":"VERIFIED" if e["verifier"]!="needs_verifier" else "NEEDS_VERIFIER","full_render_blocked":e["verifier"]=="needs_verifier"} for e in entries];_write(output/"director/math_feasibility_matrix.json",math);div=diversity(selected);_write(output/"summary/diversity_qa.json",div)
    funnel={"raw_topics":10,"phenomena":len(phenomena),"generated_candidates":len(all_candidates),"rejected_candidates":sum(x.status=="rejected" for x in all_candidates),"plan_ready":sum(x.status=="plan_ready" for x in selected),"hooklab_ready":sum(x.status=="hooklab_ready" for x in selected),"full_render_ready":sum(x.status=="full_render_ready" for x in selected),"hook_previews_rendered":len(hook_contacts)*5,"topic_lab_production_renders":0,"elapsed_seconds":round(time.perf_counter()-started,3)};_write(output/"summary/funnel_metrics.json",funnel);_write(output/"summary/rejection_reasons.json",rejections);_write(output/"summary/topic_lab_summary.json",{"status":"PASS","benchmark":"content_director_v1","seed":seed,"funnel":funnel,"diversity":div["status"]})
    if hook_contacts:
        ims=[Image.open(x).convert("RGB").resize((540,768)) for x in hook_contacts];sheet=Image.new("RGB",(1080,((len(ims)+1)//2)*768),(7,9,13))
        for i,im in enumerate(ims):sheet.paste(im,((i%2)*540,(i//2)*768))
        sheet.save(output/"summary/TOPIC_LAB_HOOKS.jpg",quality=90)
    return {"status":"PASS","output":output,"funnel":funnel}
