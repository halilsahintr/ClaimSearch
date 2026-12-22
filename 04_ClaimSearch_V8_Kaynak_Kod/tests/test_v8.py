import unittest
from unittest.mock import patch
import numpy as np
from fastapi.testclient import TestClient
from claimsearch.api import app
from claimsearch.engine import ClaimEngine

class V8Tests(unittest.TestCase):
    def test_empty_smart_offers_explicit_methods(self):
        with TestClient(app) as client, patch("claimsearch.api.engine") as engine:
            engine.return_value.smart_search.return_value={"groups":{"smart":[]},"method":"smart"}
            r=client.post("/api/search/site",json={"query":"test claim","source_language":"en","method":"smart"})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()["groups"]["site"],[])
            self.assertTrue(r.json()["relevance_filtered"])
            self.assertEqual(r.json()["alternative_methods"],["bm25","semantic"])
    def test_strict_matches_do_not_offer_fallback(self):
        with TestClient(app) as client, patch("claimsearch.api.engine") as engine:
            engine.return_value.smart_search.return_value={"groups":{"smart":[{"doc_id":1}]},"method":"smart"}
            r=client.post("/api/search/site",json={"query":"test claim","source_language":"en","method":"smart"})
            self.assertEqual(r.json()["alternative_methods"],[])
    def test_raw_search_disclosed(self):
        with TestClient(app) as client, patch("claimsearch.api.engine") as engine:
            engine.return_value.search.return_value={"groups":{"bm25":[]},"method":"bm25"}
            r=client.post("/api/search/site",json={"query":"test claim","source_language":"en","method":"bm25"})
            self.assertFalse(r.json()["relevance_filtered"])
            self.assertEqual(r.json()["alternative_methods"],[])
    def test_lexical_no_zero_padding(self):
        engine=ClaimEngine.__new__(ClaimEngine)
        engine.ids=np.array([1,2,3])
        engine.documents=[{"doc_id":i,"title":str(i),"abstract":[]} for i in engine.ids]
        with patch.object(engine,"all_scores",return_value={"bm25":np.array([1.,0.,0.])}):
            result=engine.search("test","bm25",5)
        self.assertEqual([r["doc_id"] for r in result["groups"]["bm25"]],[1])
    def test_benchmark_scope_and_version(self):
        with TestClient(app) as client:
            data=client.get("/api/info").json()
        self.assertEqual(data["version"],"8.0.0")
        self.assertEqual(data["beir_evaluated"],300)
        self.assertEqual(data["beir_qrels"],339)
