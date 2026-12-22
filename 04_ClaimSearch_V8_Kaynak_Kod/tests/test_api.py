import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from claimsearch.api import app

class ApiTests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)
    def test_home(self):
        r=self.client.get("/")
        self.assertEqual(r.status_code,200)
        self.assertIn("ClaimSearch",r.text)
    def test_static(self):
        self.assertEqual(self.client.get("/static/app.js").status_code,200)
    def test_info(self):
        self.assertEqual(self.client.get("/api/info").json()["corpus"],5183)
    def test_search(self):
        with patch("claimsearch.api.engine") as e:
            e.return_value.smart_search.return_value={"groups":{"smart":[{"doc_id":1}]},"method":"smart"}
            r=self.client.post("/api/search",json={"query":"Vitamin D deficiency affects bone health.","method":"smart","top_k":5})
            self.assertEqual(r.status_code,200)
            self.assertEqual(len(r.json()["groups"]["smart"]),1)
            e.return_value.smart_search.assert_called_once_with("Vitamin D deficiency affects bone health.",5)
    def test_validation(self):
        for bad in [{"query":""},{"query":"test","top_k":0},{"query":"test","method":"other"}]:
            self.assertEqual(self.client.post("/api/search",json=bad).status_code,422)
    def test_whitespace(self):
        self.assertEqual(self.client.post("/api/search",json={"query":" "}).status_code,400)
    def test_metrics(self):
        payload=self.client.get("/api/metrics").json()
        self.assertEqual(payload["n_queries"],188)
        self.assertEqual(len(payload["rows"]),12)
    def test_paper(self):
        self.assertEqual(self.client.get("/api/paper/4983").status_code,200)
        self.assertEqual(self.client.get("/api/paper/-1").status_code,404)
    def test_examples(self):
        self.assertEqual(len(self.client.get("/api/examples").json()),8)
