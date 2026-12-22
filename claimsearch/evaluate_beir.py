"""Evaluate on the official BEIR/SciFact test qrels, using bundled SciFact materials."""
from pathlib import Path
import csv,json,argparse
import numpy as np
from .engine import ClaimEngine,ROOT,read_jsonl,rank,rrf,inverse_ranks
from .evaluate import metrics_at_k

def evaluate(root=ROOT,out=None):
    root=Path(root)
    out=Path(out or root/"results/reproduced_beir");out.mkdir(parents=True,exist_ok=True)
    with (root/"data/beir_test_qrels.tsv").open(encoding="utf-8") as f:
        rows=list(csv.DictReader(f,delimiter="\t"))
    refs={}
    for r in rows:
        if int(r["score"])>0:refs.setdefault(int(r["query-id"]),set()).add(int(r["corpus-id"]))
    # BEIR test uses the original SciFact development query IDs.
    queries={r["id"]:r["claim"] for r in read_jsonl(root/"data/claims_dev.jsonl")}
    assert set(queries)==set(refs) and len(refs)==300 and sum(map(len,refs.values()))==339
    e=ClaimEngine(root)
    assert all(gold<=set(e.ids) for gold in refs.values())
    records=[];rankings=[]
    order=sorted(refs); qvec=e.encode(queries[q] for q in order); mat=e.load_embeddings()
    embeddings=qvec@mat.T
    for cid,b in zip(order,embeddings):
        a=e.lexical(queries[cid]); gold=refs[cid]
        for method,scores in (("BM25",a),("Semantic",b),("Hybrid RRF",rrf(a,b) if np.any(a) else 1/(60+inverse_ranks(b)))):
            ids=e.ids[rank(scores)]
            rankings.append({"claim_id":cid,"claim":queries[cid],"model":method,"relevant_ids":";".join(map(str,sorted(gold))),"top5_ids":";".join(str(x) for x in ids[:5]),"missed_ids":";".join(map(str,sorted(gold-set(ids[:5]))))})
            for k in (1,5,10,20):
                records.append({"claim_id":cid,"model":method,"K":k,**metrics_at_k(ids,gold,k)})
    aggregate=[]
    keys=("Precision","Recall","MRR","nDCG","HitRate")
    for method in ("BM25","Semantic","Hybrid RRF"):
        for k in (1,5,10,20):
            sel=[r for r in records if r["model"]==method and r["K"]==k]
            aggregate.append({"model":method,"K":k,**{key:float(np.mean([r[key] for r in sel])) for key in keys}})
    for name,items in (("beir_model_comparison.csv",aggregate),("beir_per_query_metrics.csv",records),("beir_top5_rankings.csv",rankings)):
        with (out/name).open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
    print("BEIR SciFact",len(refs),"queries",sum(map(len,refs.values())),"relevance judgments")
    for r in aggregate:
        if r["K"]==5:print(r)
    return aggregate
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path)
    args=parser.parse_args();evaluate(out=args.out)
