import unittest
from claimsearch.engine import ClaimEngine

class SemanticIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.e=ClaimEngine()
    def test_compare(self):
        result=self.e.search("Vitamin D deficiency affects bone health.","compare",5)
        self.assertEqual(set(result["groups"]),{"bm25","semantic","hybrid"})
        for rows in result["groups"].values():
            self.assertEqual(len(rows),5)
            self.assertEqual(len({r["doc_id"] for r in rows}),5)
        self.assertTrue(all(r["bm25_rank"] and r["semantic_rank"] for r in result["groups"]["hybrid"]))
