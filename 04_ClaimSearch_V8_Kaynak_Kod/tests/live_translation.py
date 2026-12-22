"""Real local model smoke test; requires installed model package."""
import json
import time
from claimsearch.translation import translator, LANGUAGES
from fastapi.testclient import TestClient
from claimsearch.api import app
from claimsearch.engine import ROOT
m=translator()
sample="Vitamin D is important for bone health."
results={}
for code in LANGUAGES:
    start=time.perf_counter()
    output=m.translate(sample,"en",code)
    assert output.strip()
    results[code]={"output":output,"seconds":round(time.perf_counter()-start,2)}
    print(code,results[code],flush=True)
client=TestClient(app)
response=client.post("/api/search",json={"query":"D vitamini eksikliği kemik sağlığını olumsuz etkiler.","source_language":"tr","top_k":3})
assert response.status_code==200,response.text
data=response.json()
assert len(data["groups"]["smart"])==3
print("TR query ->",data["translated_query"],flush=True)
paper_id=data["groups"]["smart"][0]["doc_id"]
p=client.post(f"/api/paper/{paper_id}/translate",json={"target_language":"tr"})
assert p.status_code==200,p.text
out=p.json()
assert out["abstract"].strip() and out["title"]!=out["original_title"]
print("Paper ->",out["title"],flush=True)
(ROOT/"results/translation_live.json").write_text(json.dumps({"sample":sample,"language_outputs":results,"query":data["translated_query"],"paper_id":paper_id,"paper_title":out["title"],"paper_abstract":out["abstract"]},ensure_ascii=False,indent=2),encoding="utf-8")
