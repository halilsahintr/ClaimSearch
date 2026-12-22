import unittest
import numpy as np
from claimsearch.engine import ClaimEngine, tokens, rank, rrf
from claimsearch.evaluate import metrics_at_k

class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.e=ClaimEngine()
    def test_dataset(self):
        self.assertEqual(len(self.e.ids),5183)
        self.assertEqual(len(set(self.e.ids)),5183)
    def test_tokens(self):
        self.assertEqual(tokens("Vitamin-D, 2.5%"),["vitamin","d","2","5"])
    def test_embedding_integrity(self):
        self.assertEqual(self.e.load_embeddings().shape,(5183,384))
    def test_ranking(self):
        self.assertEqual(rank([2,2,1]).tolist(),[0,1,2])
    def test_rrf(self):
        self.assertTrue(np.allclose(rrf([3,2,1],[1,2,3]),rrf([1,2,3],[3,2,1])))
    def test_metrics(self):
        self.assertEqual(metrics_at_k([1,2,3],{2},3)["MRR"],.5)
        self.assertEqual(metrics_at_k([1,2,3],{4},3)["Recall"],0)
        self.assertEqual(metrics_at_k([1,2,3],{1,2},2)["nDCG"],1)
    def test_lexical(self):
        r=self.e.search("Vitamin D deficiency affects bone health.","bm25",5)
        self.assertEqual(len(r["groups"]["bm25"]),5)
        self.assertEqual(r["groups"]["bm25"][0]["doc_id"],30720103)
    def test_bad_query(self):
        with self.assertRaises(ValueError): self.e.search("  ")
    def test_no_match(self):
        self.assertEqual(self.e.search("zzzxxyyqnotaword","bm25")["groups"]["bm25"],[])
