import json
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from claimsearch.api import app
from claimsearch.engine import ROOT
from claimsearch.translation import LANGUAGES, RTL, LocalTranslator, resolve_language

class TranslationTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
    def test_language_catalog(self):
        self.assertEqual(len(LANGUAGES),199)
        self.assertIn("tr",LANGUAGES)
        payload=self.client.get("/api/languages").json()["languages"]
        self.assertEqual({x["code"] for x in payload},set(LANGUAGES))
        self.assertEqual({x["code"] for x in payload if x["rtl"]},RTL)
    def test_all_locale_keys(self):
        packs=json.loads((ROOT/"static/i18n.json").read_text(encoding="utf-8"))
        self.assertTrue(set(packs).issubset(set(LANGUAGES)))
        for code,strings in packs.items():
            self.assertEqual(set(strings),set(packs["en"]),code)
            self.assertTrue(all(v.strip() for v in strings.values()),code)
    def test_identity_translation(self):
        self.assertEqual(LocalTranslator().translate("Example","en","en"),"Example")
    def test_auto_detection(self):
        self.assertEqual(resolve_language("D vitamini eksikliği kemik sağlığını olumsuz etkiler.","auto"),"tr")
        self.assertEqual(resolve_language("Vitamin D deficiency affects bone health.","en"),"en")
    def test_unknown_language(self):
        r=self.client.post("/api/search",json={"query":"Claim","source_language":"xx"})
        self.assertEqual(r.status_code,400)
    def test_multilingual_search_forwarding(self):
        with patch("claimsearch.api.translator") as mocked, patch("claimsearch.api.engine") as e:
            e.return_value.smart_search.return_value={"groups":{"smart":[{"doc_id":i} for i in range(3)]}}
            mocked.return_value.translate.return_value="Vitamin D deficiency affects bone health."
            r=self.client.post("/api/search",json={"query":"D vitamini eksikliği kemik sağlığını etkiler.","source_language":"tr","top_k":3})
            self.assertEqual(r.status_code,200)
            data=r.json()
            self.assertEqual(data["translated_query"],"Vitamin D deficiency affects bone health.")
            self.assertEqual(data["source_language"],"tr")
            self.assertEqual(len(data["groups"]["smart"]),3)
            mocked.return_value.translate.assert_called_once_with(data["original_query"],"tr","en")
    def test_paper_original(self):
        r=self.client.post("/api/paper/4983/translate",json={"target_language":"en"})
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["title"],r.json()["original_title"])
        self.assertFalse(r.json()["machine_translated"])
    def test_paper_translation_forwarding(self):
        with patch("claimsearch.api.translator") as mocked:
            mocked.return_value.translate_many.return_value=("Başlık","Özet")
            r=self.client.post("/api/paper/4983/translate",json={"target_language":"tr"})
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()["title"],"Başlık")
            self.assertEqual(r.json()["abstract"],"Özet")
            self.assertTrue(r.json()["machine_translated"])
            self.assertNotEqual(r.json()["original_title"],"Başlık")
    def test_invalid_paper_translation(self):
        self.assertEqual(self.client.post("/api/paper/4983/translate",json={"target_language":"xx"}).status_code,400)
        self.assertEqual(self.client.post("/api/paper/-1/translate",json={"target_language":"tr"}).status_code,404)
