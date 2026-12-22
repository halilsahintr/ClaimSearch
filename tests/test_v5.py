from tempfile import TemporaryDirectory
from pathlib import Path
import os, json, unittest, sqlite3
from unittest.mock import patch
from fastapi.testclient import TestClient
from claimsearch.api import app
from claimsearch.translation import LANGUAGES
from claimsearch import accounts

class V5Tests(unittest.TestCase):
 def setUp(self):
    self.tmp=TemporaryDirectory()
    self.env=patch.dict(os.environ,{"CLAIMSEARCH_ACCOUNT_DB":str(Path(self.tmp.name)/"accounts.sqlite3"),"CLAIMSEARCH_LOCALE_CACHE":str(Path(self.tmp.name)/"locales")})
    self.env.start();self.client=TestClient(app,headers={"X-ClaimSearch":"1"})
 def tearDown(self):
    self.client.close();self.env.stop();self.tmp.cleanup()
 def create(self,client=None,name="halil"):
    c=client or self.client
    r=c.post("/api/account/register",json={"username":name,"display":"Researcher","password":"secure-test-12345"})
    self.assertEqual(r.status_code,200,r.text);return r.json()
 def test_optional_guest(self):
    self.assertIsNone(self.client.get("/api/account/me").json()["user"])
    self.assertEqual(self.client.get("/api/account/saved").status_code,401)
    self.assertEqual(self.client.get("/").status_code,200)
    self.assertEqual(self.client.get("/api/account/suggestions").status_code,401)
 def test_password_hash_cookie_and_relogin(self):
    d=self.create()
    with accounts.database() as db:
        u=db.execute("SELECT * FROM users").fetchone()
        self.assertNotIn("secure-test-12345",u["password"]);self.assertNotEqual(u["recovery"],d["recovery_code"])
        token=self.client.cookies.get(accounts.COOKIE)
        self.assertNotEqual(db.execute("SELECT token FROM sessions").fetchone()[0],token)
    self.client.post("/api/account/logout")
    self.assertIsNone(self.client.get("/api/account/me").json()["user"])
    bad=self.client.post("/api/account/login",json={"username":"halil","password":"bad"})
    self.assertEqual(bad.status_code,401)
    r=self.client.post("/api/account/login",json={"username":"halil","password":"secure-test-12345"})
    self.assertEqual(r.status_code,200);self.assertIn("HttpOnly",r.headers["set-cookie"]);self.assertIn("SameSite=strict",r.headers["set-cookie"])
 def test_reset_rotates_recovery_and_revokes_sessions(self):
    d=self.create();old=TestClient(app,headers={"X-ClaimSearch":"1"});old.cookies.set(accounts.COOKIE,self.client.cookies.get(accounts.COOKIE))
    r=self.client.post("/api/account/reset",json={"username":"halil","recovery":d["recovery_code"],"password":"another-password123"})
    self.assertEqual(r.status_code,200);self.assertNotEqual(r.json()["recovery_code"],d["recovery_code"])
    self.assertIsNone(old.get("/api/account/me").json()["user"])
    self.assertEqual(self.client.post("/api/account/reset",json={"username":"halil","recovery":d["recovery_code"],"password":"new-password1234"}).status_code,401)
    old.close()
 def test_csrf_and_headers(self):
    self.assertEqual(TestClient(app).post("/api/account/logout").status_code,403)
    self.assertEqual(self.client.post("/api/account/logout",headers={"Origin":"https://evil.example"}).status_code,403)
    self.assertEqual(self.client.get("/",headers={"Host":"evil.example"}).status_code,400)
    h=self.client.get("/api/account/me").headers;self.assertEqual(h["cache-control"],"no-store");self.assertIn("frame-ancestors 'none'",h["content-security-policy"])
 def test_saves_are_account_scoped_and_persist(self):
    self.create()
    r=self.client.put("/api/account/saved/4983",json={})
    self.assertEqual(r.status_code,200,r.text)
    self.client.post("/api/account/logout")
    other=TestClient(app,headers={"X-ClaimSearch":"1"});self.create(other,"other")
    self.assertEqual(other.get("/api/account/saved").json()["papers"],[])
    self.assertEqual(self.client.post("/api/account/login",json={"username":"halil","password":"secure-test-12345"}).status_code,200)
    self.assertEqual(len(self.client.get("/api/account/saved").json()["papers"]),1)
    self.client.delete("/api/account/saved/4983")
    self.assertEqual(self.client.get("/api/account/saved").json()["papers"],[])
    other.close()
 def test_preferences(self):
    self.create();r=self.client.put("/api/account/preferences",json={"theme":"forest","language":"ko","display":"New name"})
    self.assertEqual(r.status_code,200);self.assertEqual(self.client.get("/api/account/me").json()["user"]["theme"],"forest")
 def test_suggestions_pending_only(self):
    self.create();r=self.client.post("/api/account/suggestions",json={"topic":"Quantum mechanics","detail":"Suggested subject","link":"https://doi.org/10.1234/test"})
    self.assertEqual(r.status_code,200);self.assertEqual(r.json()["status"],"pending")
    self.assertEqual(self.client.get("/api/account/suggestions").json()["requests"][0]["id"],r.json()["id"])
    self.assertEqual(self.client.post("/api/account/suggestions",json={"topic":"Valid topic","link":"javascript:alert(1)"}).status_code,400)
 def test_catalog_and_ui(self):
    self.assertEqual(len(LANGUAGES),199);self.assertFalse(any(code in {"heb_Hebr","kmr_Latn","ckb_Arab"} for _,code in LANGUAGES.values()))
    self.assertEqual(self.client.get("/api/locale/tr").status_code,200)
    self.assertEqual(self.client.get("/api/locale/en").status_code,200)
    self.assertEqual(self.client.get("/api/locale/he").status_code,400)
    with patch("claimsearch.ui_locales.translator") as tr:
        tr.return_value.translate_many.side_effect=lambda texts,*_:tuple("Test "+x for x in texts)
        with patch("claimsearch.ui_locales.ROOT",Path(__file__).resolve().parents[1]):
            r=self.client.get("/api/locale/ko")
        self.assertEqual(r.status_code,200,r.text);self.assertEqual(set(r.json()["strings"]),set(self.client.get("/api/locale/en").json()["strings"]))
 def test_site_strict_scifact_without_web(self):
    with patch("claimsearch.api.engine") as e,patch("claimsearch.api.live_store") as live:
        e.return_value.smart_search.return_value={"groups":{"smart":[{"doc_id":1,"score":.5}]},"method":"smart"}
        live.return_value.local_search.return_value=([{"doc_id":"live-a","score":.8}],1)
        r=self.client.post("/api/search/site",json={"query":"Test claim","source_language":"en"})
        self.assertEqual(r.status_code,200,r.text);self.assertEqual(len(r.json()["groups"]["site"]),1)
        live.assert_not_called()
 def test_beir_benchmark(self):
    d=self.client.get("/api/metrics/beir").json();self.assertEqual(d["n_queries"],300);self.assertEqual(d["n_qrels"],339)
    rows={r["model"]:r["Recall"] for r in d["rows"] if r["K"]==5}; self.assertAlmostEqual(rows["BM25"],.7284444444444444);self.assertAlmostEqual(rows["Semantic"],.6018333333333333)
 def test_ui_search_controls(self):
    h=self.client.get("/").text;self.assertIn('id="local-tab"',h);self.assertIn('id="web-tab"',h);self.assertIn('id="profile-settings"',h);self.assertIn('data-theme="ocean"',h);self.assertNotIn("modelsReady",h);self.assertNotIn('class="example"',h)

 def test_manual_language_and_count_limit(self):
    for path in ("/api/search/site","/api/live/search"):
        self.assertEqual(self.client.post(path,json={"query":"test claim","source_language":"auto"}).status_code,400)
        self.assertEqual(self.client.post(path,json={"query":"test claim","source_language":"en","top_k":50}).status_code,422)
    h=self.client.get("/").text
    self.assertNotIn("<option>50</option>",h)
    self.assertNotIn('id="import-saved"',h)
 def test_explicit_methods(self):
    from unittest.mock import patch
    with patch("claimsearch.api.engine") as e:
        for method in ("bm25","semantic"):
            e.return_value.search.return_value={"groups":{method:[{"doc_id":4983}]},"method":method}
            r=self.client.post("/api/search/site",json={"query":"test claim","method":method,"source_language":"en"})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()["groups"]["site"][0]["doc_id"],4983)
            e.return_value.search.assert_called_with("test claim",method,5)
 def test_new_account_store_default(self):
    with patch.dict(os.environ,{},clear=True):
        self.assertEqual(accounts.db_path().name,"accounts_v7.sqlite3")
        self.assertEqual(accounts.COOKIE,"claimsearch_session_v7")
 def test_old_account_is_not_migrated(self):
    self.create()
    old_cookie=self.client.cookies.get(accounts.COOKIE)
    with patch.dict(os.environ,{"CLAIMSEARCH_ACCOUNT_DB":str(Path(self.tmp.name)/"accounts_v7.sqlite3")}):
        self.assertIsNone(self.client.get("/api/account/me").json()["user"])
        self.assertEqual(self.client.post("/api/account/login",json={"username":"halil","password":"secure-test-12345"}).status_code,401)
        self.create()
        self.assertNotEqual(self.client.cookies.get(accounts.COOKIE),old_cookie)
        self.assertEqual(self.client.get("/api/account/saved").json()["papers"],[])
