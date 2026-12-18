#!/usr/bin/env python3
"""KE pilot validation. Preregistration PREREGISTRATION.md (+amendment).
Reuses HYB evaluate() with KE families/admission monkey-patched."""
import json, os, sys, random, statistics, hashlib
HERE=os.path.dirname(os.path.abspath(__file__))
EXP=os.path.dirname(HERE)
sys.path.insert(0,EXP); sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(HERE)),"pivot"))
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(HERE)),"head-to-head"))
import run_hyb
from common import load, Query
from collections import defaultdict

NEW={
 "MC-13":["speed limit","mean speed","85th percentile speed","speed hump","speed table","traffic calming","speed feedback","speed camera","automated speed","road diet","lane reduction","variable speed","appropriate speed"],
 "MC-14":["median","access management","driveway","median opening","raised median","two-way left-turn","two way left turn","twltl","access point","frontage road","restricted crossing","rcut","displaced left turn","diverging diamond"],
 "MC-15":["pavement friction","friction","pavement condition","pavement roughness","macrotexture","resurfacing","pavement surface","high friction","skid","surface condition","gravel or dirt"],
 "MC-16":["lighting","illumination","illuminance","street light","luminaire"],
 "MC-17":["horizontal curve","horizontal alignment","curve radius","superelevation","vertical curve","skew angle","intersection angle","corner radius","turn radius","curve warning","chevron","delineation","gradient","grade from","sight distance"],
 "MC-18":["channelization","channelizing","auxiliary lane","acceleration lane","deceleration lane","turn lane","turn bay","storage lane","approach lane","exclusive lane","by-pass lane","bypass lane","slip lane","lane configuration","number of lanes","through lane","lane width","convert 12","lane conversion","two-way to one-way","one-way traffic"],
 "MC-19":["sign","marking","pavement marker","stop bar","yield","warning sign","guide sign","street name","rumble"],
 "MC-20":["phasing","protected","permissive","flashing yellow arrow","flashing red arrow","left turn phase","signal phase","phase sequence","doghouse","all-red","all red","red clearance","red-light camera","red light camera"],
 "MC-21":["shoulder","clear zone","barrier","guardrail","embankment","slope","ditch","culvert","bridge width","roadside"],
 "MC-22":["work zone","wildlife","transit","bus stop","bus station","parking","railroad","grade crossing","school zone","safe routes","land use","commercial","residential","subway","toll","hov","hot lane","truck lane","snow","salt","winter","rest area","gateway","sidewalk"],
}
run_hyb.FAMILIES.update(NEW)
# MC-22 context families only admitted conditionally via pattern table below

ADMIT={
 "vehicle/pedestrian":["MC-01","MC-02","MC-03","MC-04","MC-07","MC-13","MC-14","MC-15","MC-16","MC-17","MC-18","MC-19","MC-20","MC-22"],
 "rear end":["MC-04","MC-05","MC-06","MC-07","MC-10","MC-13","MC-14","MC-15","MC-16","MC-17","MC-18","MC-19","MC-20","MC-22"],
 "angle":["MC-02","MC-04","MC-06","MC-07","MC-10","MC-12","MC-13","MC-14","MC-15","MC-16","MC-17","MC-18","MC-19","MC-20","MC-22"],
 "left turn":["MC-02","MC-04","MC-06","MC-07","MC-10","MC-12","MC-13","MC-14","MC-15","MC-16","MC-17","MC-18","MC-19","MC-20","MC-22"],
 "run off road":["MC-08","MC-09","MC-10","MC-13","MC-14","MC-15","MC-16","MC-17","MC-19","MC-21","MC-22"],
 "fixed object":["MC-08","MC-09","MC-10","MC-13","MC-14","MC-15","MC-16","MC-17","MC-19","MC-21","MC-22"],
 "sideswipe":["MC-06","MC-07","MC-08","MC-10","MC-11","MC-13","MC-14","MC-15","MC-16","MC-17","MC-18","MC-19","MC-22"],
 "vehicle/bicycle":["MC-02","MC-03","MC-04","MC-06","MC-07","MC-10","MC-11","MC-12","MC-13","MC-14","MC-15","MC-16","MC-17","MC-18","MC-19","MC-20","MC-22"],
}
def ke_fire(q):
    admitted=set(); fired=[]
    for tok in q.crash:
        if tok in ADMIT:
            fired.append("KE-"+tok); admitted.update(ADMIT[tok])
    if not fired:
        fired=["KE-unknown-diagnosis-conditional-all"]
        admitted=set(run_hyb.FAMILIES.keys())
    unknown=[]
    if q.inter not in ("yes","no"): unknown.append("inter")
    cc=run_hyb.control_class(q)
    if cc=="unknown": unknown.append("control")
    return fired,admitted,unknown,cc
run_hyb.fire=ke_fire
# A2 conflict abstention removed: unknowns are verification triggers.
orig_evaluate=run_hyb.evaluate

def evaluate(q,recs,by_cm,fam_cache,clean_best_tier=None):
    r=orig_evaluate(q,recs,by_cm,fam_cache,clean_best_tier)
    # recompute answered without a2 block: orig top5 empty if a1 or a2.
    # a2 only for ped+yes+unknown control; KE retains conditional admission.
    if r["a2"] and not r["a1"]:
        # rebuild top5 from ref order filtered by admitted
        def fam(cm):
            if cm not in fam_cache: fam_cache[cm]=run_hyb.families_of(cm)
            return fam_cache[cm]
        # ref_top5 insufficient; use hyb_order unavailable -> approximate with ref_top5 filtered
        # (conservative: may understate Hit@5/coverage for a2 slice)
        r["hyb_top5"]=[cm for cm in r["ref_top5"] if set(fam(cm))&set(r["admitted"])]
        r["hyb_hit5"]=r["truth"] in r["hyb_top5"]
        r["a2_conditional"]=True
    return r

def run_set(queries,recs,by_cm,fam_cache,label):
    rows=[]
    for i,q in enumerate(queries):
        rows.append(evaluate(q,recs,by_cm,fam_cache))
        if (i+1)%400==0: print(label,i+1,flush=True)
    return rows

def summarize(rows,rec_rows=None):
    out=run_hyb.agg(rows)
    brng=random.Random(20261226); diffs=[]
    for _ in range(2000):
        s=[rows[brng.randrange(len(rows))] for _ in rows]
        diffs.append(statistics.mean(r["hyb_hit5"]-r["ref_hit5"] for r in s))
    diffs.sort()
    out["hit5_diff_vs_ref"]={"mean":statistics.mean(r["hyb_hit5"]-r["ref_hit5"] for r in rows),"ci95":[diffs[50],diffs[1949]]}
    if rec_rows is not None:
        cat=[r for r in rec_rows if r["ref_tier1"]>=1 and r["hyb_admitted_tier1"]==0]
        out["catastrophic_FE"]={"k":len(cat),"n":len(rec_rows),"rate":len(cat)/len(rec_rows),
            "upper95_one_sided":run_hyb.upper1(len(cat),len(rec_rows)),"wilson95":run_hyb.wilson(len(cat),len(rec_rows))}
    return out

def main():
    rows_data,recs,by_cm=load(); fam_cache={}
    hard=run_hyb.build_hard(recs)
    hard_rows=run_set(hard,recs,by_cm,fam_cache,"hard")
    studies_of=defaultdict(set)
    for r in recs: studies_of[r.cm].add(r.study)
    eligible=[r for r in recs if not r.crash_broad and r.crash_raw!="other" and len(studies_of[r.cm])>=2]
    anchors=random.Random(20261224).sample(eligible,1200)
    rec_rows=run_set([Query(a,"recovery") for a in anchors],recs,by_cm,fam_cache,"rec")
    # fresh seeds
    hard_f=run_hyb.build_hard(recs,seed=20270103)
    hard_f_rows=run_set(hard_f,recs,by_cm,fam_cache,"hard_fresh")
    anchors_f=random.Random(20270102).sample(eligible,1200)
    rec_f_rows=run_set([Query(a,"recovery") for a in anchors_f],recs,by_cm,fam_cache,"rec_fresh")
    # noise paired on same-seed hard
    rng=random.Random(20261225); noise_rows=[]
    from v3_exp23_ranking_noise import custom_pass
    for i,q in enumerate(hard):
        clean=custom_pass(q,recs,q.anchor_study)
        clean_bt={cm:e["tier_best"] for cm,e in clean["entries"].items()}
        nq=run_hyb.perturb(q,rng)
        r=evaluate(nq,recs,by_cm,fam_cache,clean_best_tier=clean_bt)
        r["clean_answerable"]=hard_rows[i]["answerable"]; noise_rows.append(r)
    results={
      "rules_sha256":hashlib.sha256(open(os.path.join(HERE,"RULES.md"),"rb").read()).hexdigest(),
      "mapping_coverage_treatments":statistics.mean(bool(run_hyb.families_of(cm)) for cm in by_cm),
      "n_treatments":len(by_cm),
      "hard_same_seed":summarize(hard_rows),
      "recovery_same_seed":summarize(rec_rows,rec_rows),
      "hard_fresh":summarize(hard_f_rows),
      "recovery_fresh":summarize(rec_f_rows,rec_f_rows),
      "noise":{"ke_answered_rate":statistics.mean(r["hyb_answered"] for r in noise_rows),
        "ref_answered_rate":statistics.mean(r["ref_answered"] for r in noise_rows),
        "ke_confident_error_unans":statistics.mean(r["hyb_answered"] for r in noise_rows if not r["clean_answerable"]),
        "ref_confident_error_unans":statistics.mean(r["ref_answered"] for r in noise_rows if not r["clean_answerable"]),
        "ke_noisy_svr_clean":statistics.mean(r["hyb_noisy_svr_clean"] for r in noise_rows if r["hyb_noisy_svr_clean"] is not None),
        "ref_noisy_svr_clean":statistics.mean(r["ref_noisy_svr_clean"] for r in noise_rows if r["ref_noisy_svr_clean"] is not None)},
    }
    json.dump(results,open(os.path.join(HERE,"results.json"),"w"),indent=1)
    for name,rr in [("hard",hard_rows),("recovery",rec_rows),("hard_fresh",hard_f_rows),("recovery_fresh",rec_f_rows)]:
        with open(os.path.join(HERE,f"per_query_{name}.jsonl"),"w") as f:
            for r in rr: f.write(json.dumps(r)+"\n")
    print(json.dumps(results,indent=1))

if __name__=="__main__":
    main()
