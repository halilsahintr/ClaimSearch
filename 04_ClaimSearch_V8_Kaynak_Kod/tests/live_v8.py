"""Real internet provider test; reports availability, preserves no cache."""
from tempfile import TemporaryDirectory
from pathlib import Path
import os,json
from fastapi.testclient import TestClient
from claimsearch.api import app
from claimsearch.engine import ROOT

def main():
    with TemporaryDirectory() as td:
        os.environ["CLAIMSEARCH_LIVE_DB"]=str(Path(td)/"live.sqlite3")
        with TestClient(app) as client:
            query={"query":"Vitamin D deficiency affects bone health.","source_language":"en","mode":"live","top_k":5,"refresh":True}
            response=client.post("/api/live/search",json=query)
            assert response.status_code==200,response.text
            data=response.json();rows=[p for group in data["groups"].values() for p in group]
            assert all(p["doc_id"].startswith("live-") and p["title"] and p["url"].startswith("https://") for p in rows)
            assert len(rows)==len({p["doc_id"] for p in rows})<=5
            out={"state":data["cache_state"],"provider_errors":data["provider_errors"],"papers":[{k:p.get(k) for k in ("doc_id","title","doi","url","providers","score")} for p in rows]}
            (ROOT/"results/v8_live_sources.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf8")
            print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
