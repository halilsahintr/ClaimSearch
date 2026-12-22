"""Audit strict site-search coverage separately from the fixed BEIR benchmark."""
import csv
import json
from pathlib import Path
from statistics import mean
from .engine import ClaimEngine, ROOT, read_jsonl, rank

def audit(root=ROOT, out=None):
    root=Path(root); out=Path(out or root/"results/smart_audit.csv")
    refs={}
    for r in csv.DictReader((root/"data/beir_test_qrels.tsv").open(encoding="utf-8"), delimiter="\t"):
        if int(r["score"])>0: refs.setdefault(int(r["query-id"]),set()).add(int(r["corpus-id"]))
    queries=read_jsonl(root/"data/claims_dev.jsonl")
    e=ClaimEngine(root)
    # Batch identical MiniLM encoding and cache scores only for measurement.
    matrix=e.encode([r["claim"] for r in queries])@e.load_embeddings().T
    rows=[]
    for item, scores in zip(queries,matrix):
        q=item["claim"]; cid=item["id"]; gold=refs[cid]
        e.semantic=lambda query, s=scores: s
        strict=e.smart_search(q,5)["groups"]["smart"]
        sids=[p["doc_id"] for p in strict]
        bm25=e.ids[rank(e.lexical(q))[:5]].tolist()
        semantic=e.ids[rank(scores)[:5]].tolist()
        rows.append({"claim_id":cid,"claim":q,"strict_count":len(sids),
                     "strict_recall":len(set(sids)&gold)/len(gold),
                     "bm25_recall":len(set(bm25)&gold)/len(gold),
                     "semantic_recall":len(set(semantic)&gold)/len(gold),
                     "strict_ids":";".join(map(str,sids)),
                     "gold_ids":";".join(map(str,sorted(gold)))})
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    empty=[r for r in rows if not r["strict_count"]]
    print(json.dumps({"queries":len(rows),"empty":len(empty),"strict_recall_at_5":mean(r["strict_recall"] for r in rows),
      "empty_with_bm25_gold":sum(r["bm25_recall"]>0 for r in empty),
      "empty_with_semantic_gold":sum(r["semantic_recall"]>0 for r in empty),
      "empty_with_either_gold":sum(r["bm25_recall"]>0 or r["semantic_recall"]>0 for r in empty)},ensure_ascii=False))
if __name__=="__main__":audit()
