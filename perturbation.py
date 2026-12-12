
import json, os, copy, csv
from spellchecker import SpellEngine
ROOT=os.path.dirname(__file__)
path=os.path.join(ROOT,"data","banking_kg.json")
with open(path,encoding="utf8") as f: original=json.load(f)
cases=[
("P1","I need to link my saving account to UPI.","ACC_SAV","SUPPORTS","PAY_UPI","savings","current"),
("P2","The current account uses RTGS for large transfers.","ACC_CUR","SUPPORTS","PAY_RTGS","current","savings"),
("P3","NEFT transfer requires an IFSC code.","PAY_NEFT","REQUIRES","ID_IFSC","IFSC","PAN"),
("P4","The loan has an interest charge.","PROD_LOAN","HAS_CHARGE","FEE_INTEREST","interest","EMI"),
("P5","SBI offers a savings account.","BANK_SBI","OFFERS","ACC_SAV","SBI","HDFC")
]
rows=[]
for cid,sentence,src,rel,tgt,candidate,rival in cases:
    eng=SpellEngine()
    kg_before,_=eng._kg_score(candidate,sentence)
    rival_kg,_=eng._kg_score(rival,sentence)
    # Controlled comparison: hold lexical/context inputs fixed and isolate graph contribution.
    cand_before=.55*.8+.35*.8+.10*kg_before
    rival_before=.55*.735+.35*.735+.10*rival_kg
    altered=copy.deepcopy(original)
    altered["relationships"]=[r for r in altered["relationships"] if not (r["source"]==src and r["type"]==rel and r["target"]==tgt)]
    eng.graph=altered
    kg_after,_=eng._kg_score(candidate,sentence)
    rival_after,_=eng._kg_score(rival,sentence)
    cand_after=.55*.8+.35*.8+.10*kg_after
    rival_after_score=.55*.735+.35*.735+.10*rival_after
    before_rec=candidate if cand_before>=rival_before else rival
    after_rec=candidate if cand_after>=rival_after_score else rival
    rows.append([cid,sentence,candidate,rival,src+"-"+rel+"->"+tgt,round(kg_before,3),round(kg_after,3),round(cand_before,3),round(cand_after,3),round(rival_before,3),round(rival_after_score,3),before_rec,after_rec])
with open(os.path.join(ROOT,"data","kg_perturbation_results.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f);w.writerow(["case_id","sentence","candidate_A","candidate_B","removed_relationship","A_KG_before","A_KG_after","A_total_before","A_total_after","B_total_before","B_total_after","recommendation_before","recommendation_after"]);w.writerows(rows)
for r in rows: print(r)
