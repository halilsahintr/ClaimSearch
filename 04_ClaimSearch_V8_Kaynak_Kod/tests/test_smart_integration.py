import unittest
from unittest.mock import patch
from claimsearch.engine import ClaimEngine
from claimsearch.translation import LocalTranslator
class SmartIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.engine=ClaimEngine()
    def test_out_of_domain(self):
        for q in ["The world is flat","Quantum computers use qubits","The moon is made of cheese","Covid vaccines reduce mortality"]:
            self.assertEqual(self.engine.smart_search(q,5)["groups"]["smart"],[],q)
    def test_relevant_queries(self):
        for q in ["Vitamin D deficiency affects bone health.","Exercise improves cardiovascular health.","Antiretroviral therapy increases tuberculosis rates."]:
            self.assertTrue(self.engine.smart_search(q,5)["groups"]["smart"],q)
    def test_models_no_http(self):
        with patch("requests.sessions.Session.request",side_effect=AssertionError("Unexpected HTTP call")) as blocked:
            self.assertTrue(ClaimEngine().smart_search("Vitamin D deficiency affects bone health.",3)["groups"]["smart"])
            tr=LocalTranslator()
            self.assertIn("vitamin",tr.translate("D vitamini kemik sağlığı için önemlidir.","tr","en").lower())
            self.assertFalse(blocked.called)
    def test_no_abstract_live(self):
        self.assertEqual(self.engine.rank_records("Earth shape curvature",[{"doc_id":"x","title":"Earth shape curvature","abstract":""}],5),[])
