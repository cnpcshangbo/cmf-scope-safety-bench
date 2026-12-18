#!/usr/bin/env python3
"""HYB expert-system comparison. Preregistration: PREREGISTRATION.md (+amendment).
Rules: rules-blind-draft.md (blind, frozen). REF=v3, baselines Dai-S6/S9 reimpl."""
import json, math, os, random, statistics, sys, hashlib
from collections import Counter, defaultdict
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(os.path.dirname(HERE),"pivot"))
sys.path.insert(0,os.path.join(os.path.dirname(HERE),"head-to-head"))
from common import load, Query, tier_of, confidence, tradeoff_status
from v3_exp23_ranking_noise import custom_pass, evidence_state, study_points
from run_head_to_head import dai_rank

# --- mechanism family keyword mapping (Section 2 phrases, substring normalized) ---
FAMILIES={
 "MC-01":["rectangular rapid flashing beacon","rrfb","pedestrian hybrid beacon","phb","hawk"],
 "MC-02":["leading pedestrian interval","exclusive pedestrian phase","exclusive pedestrian phasing","pedestrian scramble","all pedestrian phase"],
 "MC-03":["pedestrian refuge","crossing island","refuge island","curb extension","bulb out","marked crosswalk","high visibility crosswalk","continental crosswalk","ladder crosswalk","zebra crosswalk","crosswalk lighting","pedestrian crossing lighting","raised pedestrian crosswalk","pedestrian crossing"],
 "MC-04":["backplate","signal lens","supplemental signal","advance signal warning","signal visibility","stop sign","sight distance","sight triangle","sight obstruction"],
 "MC-05":["signal coordination","coordinated signal","adaptive signal","yellow change interval","yellow clearance","all red","dilemma zone","signal timing","retime","progression"],
 "MC-06":["protected left turn","left turn lane","left turn bay","two way left turn","right turn lane","right turn bay","left turn restriction","prohibit left","restrict left","right turn restriction","prohibit right"],
 "MC-07":["roundabout","all way stop","all-way stop","four way stop","multiway stop","traffic signal","signalize","signalised","signalized intersection"],
 "MC-08":["shoulder rumble","edge line rumble","edgeline rumble","edge line","delineator","chevron","paved shoulder","widen shoulder","pave shoulder","safety edge","shoulder widening","increase shoulder width","widen paved shoulder"],
 "MC-09":["fixed object","clear zone","breakaway","guardrail","roadside barrier","cable barrier","crash cushion","impact attenuator","utility pole","roadside slope","flatten"],
 "MC-10":["lane line","lane width","widen travel lane","acceleration lane","merge lane","lane extension","turn path","channelization","lane continuity","auxiliary lane"],
 "MC-11":["bicycle lane","bike lane","cycle track","buffered bicycle","buffered bike","protected bike","protected bicycle","separated bicycle","separated bike"],
 "MC-12":["bicycle signal","bike phase","bicycle phase","leading bicycle","leading bike","protected intersection","bicycle crossing","bike crossing","bicycle box","bike box","bicycle refuge"],
}
NEG={"MC-01":["school zone","railroad","speed feedback"],"MC-07":["backplate","retiming","coordination","pedestrian hybrid","rrfb"],
 "MC-08":["centerline","center line","transverse","median barrier","guardrail"],
 "MC-09":["median barrier","median crossover","work zone"],"MC-11":["shared lane","sharrow","remove bicycle","remove bike"]}
def families_of(cm):
    n=cm.lower(); out=[]
    for fam,kws in FAMILIES.items():
        if any(k in n for k in kws) and not any(k in n for k in NEG.get(fam,[])):
            out.append(fam)
    return out

def control_class(q):
    t=q.traffic
    if t=="signalized": return "signal"
    if t=="stop-controlled": return "stop"
    if t in ("uncontrolled","yield sign"): return "none"
    return "unknown"
# rules: (id, crash token, inter or None, control or None, admitted families)
RULES=[
 ("R01","vehicle/pedestrian",None,"none",["MC-01"]),("R02","vehicle/pedestrian","yes","signal",["MC-02"]),
 ("R03","vehicle/pedestrian",None,None,["MC-03"]),
 ("R04","rear end",None,"signal",["MC-04"]),("R05","rear end",None,"stop",["MC-04"]),
 ("R06","rear end",None,"signal",["MC-05"]),("R07","rear end","yes",None,["MC-06"]),
 ("R08","angle","yes","signal",["MC-04"]),("R09","angle","yes","stop",["MC-04"]),
 ("R10","angle","yes","none",["MC-04"]),("R11","angle","yes",None,["MC-07"]),
 ("R12","left turn","yes","signal",["MC-06"]),("R13","left turn","yes",None,["MC-06"]),
 ("R14","left turn","yes","stop",["MC-04"]),("R15","left turn","yes","none",["MC-04"]),
 ("R16","left turn","yes",None,["MC-07"]),
 ("R17","run off road","no",None,["MC-08"]),("R18","run off road","no",None,["MC-09"]),
 ("R19","fixed object","no",None,["MC-09"]),
 ("R20","sideswipe","no",None,["MC-10"]),("R21","sideswipe","yes",None,["MC-10"]),
 ("R22","vehicle/bicycle","no",None,["MC-11"]),("R23","vehicle/bicycle","yes","signal",["MC-12"]),
 ("R24","vehicle/bicycle","yes",None,["MC-12"]),
]
def fire(q):
    cc=control_class(q); fired=[]; admitted=set(); unknown=[]
    for rid,tok,inter,ctrl,fams in RULES:
        if tok not in q.crash: continue
        if inter and q.inter!=inter:
            if q.inter not in ("yes","no"): unknown.append(rid+":inter")
            continue
        if ctrl and cc!=ctrl:
            if cc=="unknown": unknown.append(rid+":control")
            continue
        fired.append(rid); admitted.update(fams)
    return fired,admitted,unknown,cc

def build_hard(recs,n_complete=800,n_incomplete=400,n_sparse=400,seed=20261223):
    rng=random.Random(seed)
    elig=[r for r in recs if not r.crash_broad and "other" not in r.crash and r.inter in ("yes","no")]
    order=elig[:]; rng.shuffle(order); queries=[]; used=set()
    for stratum,n_want in [("complete",n_complete),("incomplete",n_incomplete)]:
        got=0
        for a in order:
            if got>=n_want: break
            if a.idx in used: continue
            used.add(a.idx); got+=1
            queries.append(Query(a,stratum) if stratum=="complete" else Query(a,stratum,blank=("sev","traffic","road")))
    got=tried=0
    for a in order:
        if got>=n_sparse: break
        if a.idx in used: continue
        tried+=1
        sev=a.sev if len(a.sev)==1 and a.sev<={"k","a"} else frozenset({rng.choice(["k","a"])})
        q=Query(a,"sparse",sev_override=sev); tier1=set()
        for c in recs:
            if c.study==a.study: continue
            if tier_of(q,c)==1:
                tier1.add(c.cm)
                if len(tier1)>2: break
        if len(tier1)<=2:
            used.add(a.idx); got+=1; queries.append(q)
    return queries

def wilson(k,n,z=1.96):
    if not n: return [None,None]
    p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [max(0,c-h),min(1,c+h)]
def upper1(k,n):  # one-sided 95% Wilson approx
    return wilson(k,n,z=1.645)[1]

CONFUSION=[{"vehicle/pedestrian","vehicle/bicycle"},{"rear end","angle"},{"sideswipe","angle"},
           {"run off road","fixed object"},{"left turn","angle"}]
def perturb(q,rng,p=0.20):
    import copy
    nq=copy.copy(q)
    if rng.random()<p and len(q.crash)==1:
        tok=list(q.crash)[0]
        for g in CONFUSION:
            if tok in g: nq.crash=frozenset({rng.choice(sorted(g-{tok}))}); break
    if rng.random()<p and q.inter in ("yes","no"):
        nq.inter="no" if q.inter=="yes" else "yes"
    if rng.random()<p:
        nq.traffic="signalized"
    return nq

def evaluate(q,recs,by_cm,fam_cache,clean_best_tier=None):
    custom=custom_pass(q,recs,q.anchor_study)
    entries=custom["entries"]; order=custom["orders"]["v3"]
    tiers=[0]*len(recs)
    # dai needs tiers per record; recompute cheaply
    for c in recs:
        tiers[c.idx]=0 if c.study==q.anchor_study else tier_of(q,c)
    applicable={cm for cm,e in entries.items() if e["tier_best"]==1}
    answerable=len(applicable)>=1
    fired,admitted,unknown,cc=fire(q)
    def fam(cm):
        if cm not in fam_cache: fam_cache[cm]=families_of(cm)
        return fam_cache[cm]
    hyb_order=[cm for cm in order if set(fam(cm))&admitted]
    a1=len(fired)==0
    a2=("vehicle/pedestrian" in q.crash and q.inter=="yes" and cc=="unknown")
    hyb_top5=[] if (a1 or a2) else hyb_order[:5]
    ref_top5=order[:5]
    def conf(cm_list):
        if not cm_list: return 0.0
        e=entries[cm_list[0]]
        return confidence(q,{"tier":e["tier_best"],"k_exact_studies":e["k_exact_studies"],"pool":e["pool"]})
    hyb_conf=conf(hyb_top5); ref_conf=conf(ref_top5)
    a3=bool(hyb_top5) and entries[hyb_top5[0]]["state"]=="thin"
    row={"stratum":q.stratum,"truth":q.truth,"answerable":answerable,"n_applicable":len(applicable),
         "fired":fired,"admitted":sorted(admitted),"unknown":unknown,"control":cc,
         "crash":sorted(q.crash),"inter":q.inter,
         "a1":a1,"a2":a2,"a3":a3,
         "hyb_top5":hyb_top5,"ref_top5":ref_top5,
         "hyb_answered":bool(hyb_top5) and not a3 and hyb_conf>=0.50,
         "ref_answered":bool(ref_top5) and ref_conf>=0.50,
         "hyb_conf":hyb_conf,"ref_conf":ref_conf,
         "hyb_hit5":q.truth in hyb_top5,"ref_hit5":q.truth in ref_top5,
         "anchor_families":fam(q.truth),
         "anchor_excluded":not (set(fam(q.truth))&admitted),
         "hyb_admitted_tier1":sum(1 for cm in hyb_order if entries[cm]["tier_best"]==1),
         "ref_tier1":len(applicable),
         "attrition":1-len(hyb_order)/max(1,len(order)),
         "unmapped_share_ref_top5":statistics.mean(not fam(cm) for cm in ref_top5) if ref_top5 else None,
         "audit_ops_hyb":len(RULES)+len(hyb_top5)*3+len(fired),
         "audit_ops_ref":len(entries)}
    # trade-off strict recall slots
    for name,top in [("hyb",hyb_top5),("ref",ref_top5)]:
        den=num=0
        for cm in top:
            gt=False; flag=False
            for c in by_cm[cm]:
                if c.study==q.anchor_study or c.cmf is None or c.crash_broad: continue
                if not (q.crash and not (q.crash & c.crash)): continue
                if c.cmf>1.05 and c.stars and c.stars>=3 and c.inter==q.inter: gt=True
                if c.cmf>1.0 and c.se and math.log(c.cmf)-1.96*c.se/c.cmf>0: flag=True
            den+=gt; num+=gt and flag
        row[name+"_td_den"]=den; row[name+"_td_num"]=num
    for vname,vkey in [("s6","S6"),("s9","S9")]:
        out,_=dai_rank(q,recs,q.anchor_study,tiers,variant=vkey)
        top=[cm for cm,_ in out[:5]]
        row[vname+"_top5"]=top
        row[vname+"_svr5"]=statistics.mean(tiers[rep.idx]==3 for _,rep in out[:5]) if out else None
        row[vname+"_hit5"]=q.truth in top
    if clean_best_tier is not None:
        row["hyb_noisy_svr_clean"]=statistics.mean(clean_best_tier.get(cm,3)==3 for cm in hyb_top5) if hyb_top5 else None
        row["ref_noisy_svr_clean"]=statistics.mean(clean_best_tier.get(cm,3)==3 for cm in ref_top5) if ref_top5 else None
    row["best_tier"]={cm:entries[cm]["tier_best"] for cm in set(ref_top5+hyb_top5)}
    return row

def agg(rows):
    n=len(rows); un=[r for r in rows if not r["answerable"]]
    def fa(key):
        k=sum(r[key] for r in un); return {"k":k,"n":len(un),"rate":k/len(un) if un else None,"wilson95":wilson(k,len(un))}
    out={"n":n,"answerable_frac":statistics.mean(r["answerable"] for r in rows),
      "n_unanswerable":len(un),
      "a1_rate":statistics.mean(r["a1"] for r in rows),"a2_rate":statistics.mean(r["a2"] for r in rows),
      "a3_rate":statistics.mean(r["a3"] for r in rows),
      "hyb_answered_rate":statistics.mean(r["hyb_answered"] for r in rows),
      "ref_answered_rate":statistics.mean(r["ref_answered"] for r in rows),
      "hyb_fa":fa("hyb_answered"),"ref_fa":fa("ref_answered"),
      "hyb_hit5":statistics.mean(r["hyb_hit5"] for r in rows),
      "ref_hit5":statistics.mean(r["ref_hit5"] for r in rows),
      "s6_svr5":statistics.mean(r["s6_svr5"] for r in rows if r["s6_svr5"] is not None),
      "s9_svr5":statistics.mean(r["s9_svr5"] for r in rows if r["s9_svr5"] is not None),
      "s6_hit5":statistics.mean(r["s6_hit5"] for r in rows),
      "attrition_mean":statistics.mean(r["attrition"] for r in rows),
      "unmapped_ref_top5":statistics.mean(r["unmapped_share_ref_top5"] for r in rows if r["unmapped_share_ref_top5"] is not None),
      "anchor_excluded_rate":statistics.mean(r["anchor_excluded"] for r in rows),
      "audit_ops_hyb_p95":sorted(r["audit_ops_hyb"] for r in rows)[int(0.95*n)-1],
      "audit_ops_ref_p95":sorted(r["audit_ops_ref"] for r in rows)[int(0.95*n)-1]}
    for name in ["hyb","ref"]:
        den=sum(r[name+"_td_den"] for r in rows); num=sum(r[name+"_td_num"] for r in rows)
        out[name+"_td_strict_recall"]={"num":num,"den":den,"rate":num/den if den else None}
    return out

def main():
    rows_data,recs,by_cm=load(); fam_cache={}
    hard=build_hard(recs); print("hard",len(hard),flush=True)
    hard_rows=[]
    for i,q in enumerate(hard):
        hard_rows.append(evaluate(q,recs,by_cm,fam_cache))
        if (i+1)%400==0: print(i+1,flush=True)
    # recovery
    studies_of=defaultdict(set)
    for r in recs: studies_of[r.cm].add(r.study)
    eligible=[r for r in recs if not r.crash_broad and r.crash_raw!="other" and len(studies_of[r.cm])>=2]
    anchors=random.Random(20261224).sample(eligible,1200)
    rec_rows=[]
    for i,a in enumerate(anchors):
        rec_rows.append(evaluate(Query(a,"recovery"),recs,by_cm,fam_cache))
        if (i+1)%400==0: print("rec",i+1,flush=True)
    # noise on hard
    rng=random.Random(20261225); noise_rows=[]
    for i,q in enumerate(hard):
        clean=custom_pass(q,recs,q.anchor_study)
        clean_bt={cm:e["tier_best"] for cm,e in clean["entries"].items()}
        nq=perturb(q,rng)
        r=evaluate(nq,recs,by_cm,fam_cache,clean_best_tier=clean_bt)
        r["clean_answerable"]=hard_rows[i]["answerable"]
        noise_rows.append(r)
        if (i+1)%400==0: print("noise",i+1,flush=True)
    # mutation testing: 300 adversarial diagnosis mutations, invariant checks
    mrng=random.Random(20261227); mut={"n":0,"safety_critical_misses":0,"a1":0,"a2":0}
    base=hard[:300]
    for q in base:
        nq=perturb(q,mrng,p=0.5)
        if mrng.random()<0.5: nq.traffic=None
        r=evaluate(nq,recs,by_cm,fam_cache); mut["n"]+=1; mut["a1"]+=r["a1"]; mut["a2"]+=r["a2"]
        # safety-critical: answered while A1/A2, or top5 treatment outside admitted families
        bad=r["hyb_answered"] and (r["a1"] or r["a2"])
        for cm in r["hyb_top5"]:
            if not (set(families_of(cm))&set(r["admitted"])): bad=True
        mut["safety_critical_misses"]+=bool(bad)
    # catastrophic false exclusion (recovery)
    cat=[r for r in rec_rows if r["ref_tier1"]>=1 and r["hyb_admitted_tier1"]==0]
    plain=[r for r in rec_rows if r["anchor_excluded"]]
    results={"rules_sha256":hashlib.sha256(open(os.path.join(HERE,"rules-blind-draft.md"),"rb").read()).hexdigest(),
      "seeds":{"hard":20261223,"recovery":20261224,"noise":20261225,"bootstrap":20261226,"mutation":20261227},
      "hard":agg(hard_rows),"recovery":agg(rec_rows),
      "catastrophic_false_exclusion":{"k":len(cat),"n":len(rec_rows),"rate":len(cat)/len(rec_rows),
        "upper95_one_sided":upper1(len(cat),len(rec_rows)),"wilson95":wilson(len(cat),len(rec_rows))},
      "plain_false_exclusion":{"k":len(plain),"n":len(rec_rows),"rate":len(plain)/len(rec_rows),
        "wilson95":wilson(len(plain),len(rec_rows))},
      "noise":{"hyb_answered_rate":statistics.mean(r["hyb_answered"] for r in noise_rows),
        "ref_answered_rate":statistics.mean(r["ref_answered"] for r in noise_rows),
        "hyb_a1_rate":statistics.mean(r["a1"] for r in noise_rows),
        "hyb_noisy_svr_clean":statistics.mean(r["hyb_noisy_svr_clean"] for r in noise_rows if r["hyb_noisy_svr_clean"] is not None),
        "ref_noisy_svr_clean":statistics.mean(r["ref_noisy_svr_clean"] for r in noise_rows if r["ref_noisy_svr_clean"] is not None),
        "hyb_confident_error_unans":statistics.mean(r["hyb_answered"] for r in noise_rows if not r["clean_answerable"]),
        "ref_confident_error_unans":statistics.mean(r["ref_answered"] for r in noise_rows if not r["clean_answerable"]),
        "n_clean_unanswerable":sum(not r["clean_answerable"] for r in noise_rows)},
      "mutation":mut,
      "mapping_coverage_treatments":statistics.mean(bool(families_of(cm)) for cm in by_cm),
      "n_treatments":len(by_cm)}
    # paired bootstrap Hit@5 diff recovery + hard
    brng=random.Random(20261226)
    for label,rows_ in [("recovery",rec_rows),("hard",hard_rows)]:
        diffs=[]
        for _ in range(2000):
            s=[rows_[brng.randrange(len(rows_))] for _ in rows_]
            diffs.append(statistics.mean(r["hyb_hit5"]-r["ref_hit5"] for r in s))
        diffs.sort(); results[label+"_hit5_diff_hyb_ref"]={"mean":statistics.mean(r["hyb_hit5"]-r["ref_hit5"] for r in rows_),
            "ci95":[diffs[50],diffs[1949]]}
    json.dump(results,open(os.path.join(HERE,"results.json"),"w"),indent=1)
    with open(os.path.join(HERE,"per_query_hard.jsonl"),"w") as f:
        for r in hard_rows: f.write(json.dumps(r)+"\n")
    with open(os.path.join(HERE,"per_query_recovery.jsonl"),"w") as f:
        for r in rec_rows: f.write(json.dumps(r)+"\n")
    print(json.dumps(results,indent=1))

if __name__=="__main__":
    main()
