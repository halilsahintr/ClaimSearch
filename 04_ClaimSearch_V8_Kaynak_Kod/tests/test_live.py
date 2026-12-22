import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch,Mock
from fastapi.testclient import TestClient
from claimsearch.live import LiveStore,record,ProviderError,openalex,semantic_scholar,pubmed
from claimsearch.api import app

class LiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"cache.db"
        self.a=record("openalex","W1","Vitamin D and bones","Short",2024,"10.1234/test")
        self.b=record("pubmed","42","Vitamin D and bones","Longer bone health abstract",2024,None)
        self.fetch=Mock(return_value=[self.a])
        self.other=Mock(return_value=[self.b])
        self.store=LiveStore(self.path,{"openalex":self.fetch,"pubmed":self.other})
    def tearDown(self):self.tmp.cleanup()
    def test_dedup_and_cache(self):
        result=self.store.search("vitamin D",5)
        self.assertEqual(self.store.count(),1)
        row=result["groups"]["live"][0]
        self.assertEqual(set(row["providers"]),{"openalex","pubmed"})
        self.assertEqual(row["abstract"],self.b["abstract"])
        self.assertEqual(self.store.search("vitamin D",5)["cache_state"],"fresh_cache")
        self.fetch.assert_called_once()
        self.store.search("vitamin D",5,refresh=True)
        self.assertEqual(self.fetch.call_count,2)
        self.assertEqual(self.store.count(),1)
    def test_persistence_and_fallback(self):
        self.store.search("vitamin D",5)
        fail=Mock(side_effect=ProviderError("HTTP 429"))
        reopened=LiveStore(self.path,{"openalex":fail})
        self.assertEqual(reopened.count(),1)
        self.assertEqual(reopened.search("vitamin D",5,refresh=True)["cache_state"],"stale_cache")
        fallback=reopened.search("bone health",3)
        self.assertEqual(fallback["cache_state"],"offline_fallback")
        self.assertEqual(len(fallback["groups"]["cached"]),1)
        self.assertEqual(reopened.search("unrelated flowers",5,mode="cached")["groups"]["cached"],[])
    def test_cross_query_identity(self):
        self.store.fetchers={"pubmed":self.other}
        self.store.search("bones",5)
        self.store.fetchers={"openalex":self.fetch}
        self.store.search("vitamin d",5)
        self.assertEqual(self.store.count(),1)
    def test_partial_failure(self):
        self.store.fetchers["pubmed"]=Mock(side_effect=ProviderError("HTTP 429"))
        r=self.store.search("vitamin D",5)
        self.assertEqual(r["cache_state"],"live")
        self.assertEqual(r["provider_errors"],{"pubmed":"HTTP 429"})
    def test_live_api_and_translation(self):
        with patch("claimsearch.api.live_store",return_value=self.store):
            c=TestClient(app)
            r=c.post("/api/live/search",json={"query":"vitamin D","source_language":"en"})
            self.assertEqual(r.status_code,200)
            row=r.json()["groups"]["live"][0]
            self.assertEqual(c.get("/api/live/info").json()["cached_papers"],1)
            r=c.post("/api/paper/"+row["doc_id"]+"/translate",json={"target_language":"en"})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()["title"],row["title"])
    def test_openalex_parse(self):
        response=Mock();response.json.return_value={"results":[{"id":"W1","title":"Study","doi":None,"abstract_inverted_index":{"world":[1],"Hello":[0]},"publication_year":2025,"language":"en"}]}
        with patch("claimsearch.live.get",return_value=response):
            self.assertEqual(openalex("test",2)[0]["abstract"],"Hello world")
    def test_semantic_parse(self):
        response=Mock();response.json.return_value={"data":[{"paperId":"abc","title":"Study","abstract":"Summary","externalIds":{"DOI":"10.1234/foo"}}]}
        with patch("claimsearch.live.get",return_value=response):
            self.assertEqual(semantic_scholar("test",2)[0]["doi"],"10.1234/foo")
    def test_pubmed_parse(self):
        es=Mock();es.json.return_value={"esearchresult":{"idlist":["42"]}}
        ef=Mock();ef.content=b'<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>42</PMID><Article><ArticleTitle>Study <i>title</i></ArticleTitle><Abstract><AbstractText>Summary</AbstractText></Abstract><Language>eng</Language></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>'
        with patch("claimsearch.live.pubmed_get",side_effect=[es,ef]):
            self.assertEqual(pubmed("test",2)[0]["title"],"Study title")
