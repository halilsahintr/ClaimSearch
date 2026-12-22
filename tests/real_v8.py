"""Real model API checks, live provider availability separately reported."""
import json, os, tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from claimsearch.api import app
from claimsearch.engine import ROOT

def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["CLAIMSEARCH_LIVE_DB"]=str(Path(tmp)/"live.sqlite3")
        with TestClient(app) as client:
            query="D vitamini eksikliği kemik sağlığını etkiler."
            body={"query":query,"source_language":"tr","method":"bm25","top_k":5}
            r=client.post("/api/search/site",json=body); assert r.status_code==200,r.text
            data=r.json(); assert len(data["groups"]["site"])==5
            assert "vitamin" in data["translated_query"].lower()
            pid=data["groups"]["site"][0]["doc_id"]
            paper=client.get(f"/api/paper/{pid}").json()
            tr=client.post(f"/api/paper/{pid}/translate",json={"target_language":"tr"})
            assert tr.status_code==200,tr.text
            t=tr.json(); assert t["title"]!=paper["title"] and t["abstract"].strip()
            assert t["original_title"]==paper["title"] and t["original_abstract"]==paper["abstract"]
            english="Vitamin D deficiency affects bone health."
            counts={}
            for m in ("bm25","semantic","smart","hybrid"):
                for k in (5,10,20):
                    r=client.post("/api/search/site",json={"query":english,"source_language":"en","method":m,"top_k":k})
                    assert r.status_code==200,(m,k,r.text)
                    docs=r.json()["groups"]["site"]; assert 0<len(docs)<=k
                    if m!="smart": assert len(docs)==k
                    counts[f"{m}-{k}"]=len(docs)
            r=client.post("/api/live/search",json={"query":english,"source_language":"en","mode":"live","top_k":5,"refresh":True})
            assert r.status_code==200,r.text
            live=r.json(); assert all(str(x["doc_id"]).startswith("live-") for x in live["groups"].get("live",[]))
            out={"query":query,"translated_query":data["translated_query"],"paper_id":pid,"paper_original_title":paper["title"],"paper_translated_title":t["title"],"paper_translation_pass":True,"counts":counts,"real_live":{"state":live["cache_state"],"provider_errors":live["provider_errors"],"result_count":sum(len(x) for x in live["groups"].values()),"papers":[{k:paper.get(k) for k in ("doc_id","title","doi","url","providers")} for paper in live["groups"].get("live",[])]}}
            (ROOT/"results/v8_real_api.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
            print(json.dumps(out,ensure_ascii=False,indent=2),flush=True)
if __name__=="__main__":main()
