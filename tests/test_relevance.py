import unittest
from unittest.mock import patch
from claimsearch.relevance import anchors,assess,scientific_query
from claimsearch.live import LiveStore,record
from pathlib import Path
import tempfile
class GateTests(unittest.TestCase):
    def test_weak_relative_match(self):
        self.assertIsNone(assess("The world is flat","Soil erosion","world soil",.22))
    def test_good_topic(self):
        self.assertIsNotNone(assess("Vitamin D deficiency affects bone health","Vitamin D status","Vitamin D deficiency affects bones",.60))
    def test_missing_specific_concept(self):
        self.assertIsNone(assess("Covid vaccines reduce mortality","Influenza vaccination","vaccine mortality",.55,{"covid":0,"vaccine":100,"mortality":500}))
    def test_disambiguation(self):
        self.assertEqual(scientific_query("The world is flat"),"Earth shape curvature")
        self.assertEqual(scientific_query("The flat world of globalization"),"The flat world of globalization")
    def test_live_ranker_filters_before_persistence(self):
        with tempfile.TemporaryDirectory() as temp:
            doc=record("openalex","1","Irrelevant","An unrelated abstract")
            store=LiveStore(Path(temp)/"cache.sqlite",{"openalex":lambda q,k:[doc]},ranker=lambda q,rows,k:[])
            d=store.search("vitamin d",5,refresh=True)
            self.assertEqual(d["groups"]["live"],[])
            self.assertEqual(store.count(),0)
    def test_default_provider_no_key(self):
        with tempfile.TemporaryDirectory() as temp,patch.dict("os.environ",{"SEMANTIC_SCHOLAR_API_KEY":""}):
            store=LiveStore(Path(temp)/"cache.sqlite")
            self.assertEqual(set(store.fetchers),{"openalex","pubmed"})
