
import csv, os, sys
from spellchecker import SpellEngine
from collections import Counter
engine=SpellEngine()
ROOT=os.path.dirname(__file__)

def load(name):
    with open(os.path.join(ROOT,"data",name),encoding="utf-8-sig") as f:return list(csv.DictReader(f))

def score(rows, strategy, task):
    tp=fp=fn=correct=0; falsecorr=0; entity_total=entity_preserved=0
    logs=[]
    for r in rows:
        original=r["original_sentence"]; expected=r["expected_correction"]
        out=engine.correct_text(original,strategy)["corrected_text"]
        has_error=original!=expected
        predicted=out!=original
        if predicted and has_error: tp+=1
        elif predicted and not has_error: fp+=1
        elif not predicted and has_error: fn+=1
        if out==expected: correct+=1
        if predicted and not has_error: falsecorr+=1
        if task=="b" and r["error_category"] in ("alias","propernoun","unseen_entity","correct","mixed"):
            entity_total+=1
            if out==original or out==expected: entity_preserved+=1
        logs.append((r["id"],original,expected,out))
    precision=tp/(tp+fp) if tp+fp else 0
    recall=tp/(tp+fn) if tp+fn else 0
    f1=2*precision*recall/(precision+recall) if precision+recall else 0
    return {"precision":precision,"recall":recall,"f1":f1,"correction_accuracy":correct/len(rows),"false_correction_rate":falsecorr/max(sum(1 for r in rows if r["original_sentence"]==r["expected_correction"]),1),
            "named_entity_preservation":entity_preserved/entity_total if entity_total else None},logs

def main():
    for task,filename in [("a","task_a_dataset.csv"),("b","task_b_dataset.csv")]:
        rows=load(filename); print("\\nTASK",task.upper(),"N=",len(rows))
        for strategy in ["baseline","kg"]:
            m,logs=score(rows,strategy,task)
            print(strategy,{k:round(v,3) if v is not None else None for k,v in m.items()})
            with open(os.path.join(ROOT,"data",f"results_{task}_{strategy}.csv"),"w",newline="",encoding="utf-8") as f:
                w=csv.writer(f);w.writerow(["id","original","expected","predicted"]);w.writerows(logs)
if __name__=="__main__":main()
