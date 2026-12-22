"""Repeat evaluation on held-out, labeled SciFact dev claims."""
import argparse
import csv
from pathlib import Path
import numpy as np
from .engine import ClaimEngine, ROOT, read_jsonl, rank, rrf, inverse_ranks

def metrics_at_k(ranked, relevant, k):
    if not relevant or k<1:
        raise ValueError("Expected relevant IDs and positive k.")
    hits=np.asarray([int(d in relevant) for d in ranked[:k]])
    where=np.flatnonzero(hits)
    discounts=1/np.log2(np.arange(2,len(hits)+2))
    ideal=sum(1/np.log2(np.arange(2,min(k,len(relevant))+2)))
    return {"Precision":float(hits.sum()/k),"Recall":float(hits.sum()/len(relevant)),
            "MRR":float(1/(where[0]+1)) if len(where) else 0.,
            "nDCG":float(np.dot(hits,discounts)/ideal),"HitRate":float(bool(len(where)))}

def evaluate(root=ROOT, out=None):
    engine=ClaimEngine(root)
    refs=[(r["id"],r["claim"],set(map(int,r["evidence"]))) for r in read_jsonl(root/"data/claims_dev.jsonl") if r.get("evidence")]
    ids=set(engine.ids)
    assert all(gold<=ids for _,_,gold in refs)
    mat=engine.load_embeddings()
    qvec=engine.encode(q for _,q,_ in refs)
    records=[]
    for i,(cid,q,gold) in enumerate(refs):
        a=engine.lexical(q); b=mat@qvec[i]
        for method,scores in (("BM25",a),("Semantic",b),("Hybrid RRF",rrf(a,b) if np.any(a) else 1/(60+inverse_ranks(b)))):
            ranked=engine.ids[rank(scores)]
            for k in (1,5,10,20):
                records.append({"claim_id":cid,"model":method,"K":k,**metrics_at_k(ranked,gold,k)})
    out=Path(out or root/"results/reproduced"); out.mkdir(parents=True,exist_ok=True)
    fields=list(records[0])
    with (out/"per_query_metrics.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(records)
    groups=[]
    for name in ("BM25","Semantic","Hybrid RRF"):
        for k in (1,5,10,20):
            sel=[r for r in records if r["model"]==name and r["K"]==k]
            groups.append({"model":name,"K":k,**{key:float(np.mean([r[key] for r in sel])) for key in fields[3:]}})
    with (out/"model_comparison.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(groups[0])); w.writeheader(); w.writerows(groups)
    print(f"{len(refs)} labeled claims; results saved to {out}")
    for r in groups:
        if r["K"]==10: print(r)
    return groups

if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--out",type=Path)
    args=parser.parse_args(); evaluate(out=args.out)
