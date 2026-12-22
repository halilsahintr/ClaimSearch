from __future__ import annotations
from pathlib import Path
import hashlib
import json
import os
import re
import threading
import time
from typing import Iterable
from collections import Counter
import numpy as np
from rank_bm25 import BM25Okapi
from .local_models import model_path
from .relevance import assess, anchors

ROOT = Path(__file__).resolve().parents[1]
MODEL_NAME = "sentence-transformers/multi-qa-MiniLM-L6-cos-v1"
MODEL_REVISION = "b207367332321f8e44f96e224ef15bc607f4dbf0"
METHOD_NAMES = {"bm25": "BM25", "semantic": "Anlamsal", "hybrid": "Hibrit RRF"}
DIM = 384

def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]

def sha256(path: Path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()

def tokens(text: str):
    return re.findall(r"\b\w+\b", text.lower())

def rank(scores):
    return np.argsort(-np.asarray(scores), kind="stable")

def inverse_ranks(scores):
    indices = rank(scores)
    positions = np.empty(len(indices), dtype=np.int64)
    positions[indices] = np.arange(1, len(indices)+1)
    return positions

def rrf(a, b, constant=60):
    if len(a) != len(b) or constant <= 0:
        raise ValueError("Invalid RRF input.")
    return 1/(constant+inverse_ranks(a)) + 1/(constant+inverse_ranks(b))

class ClaimEngine:
    def __init__(self, root: Path = ROOT):
        self.root = Path(root)
        self.corpus_path = self.root / "data/corpus.jsonl"
        self.documents = read_jsonl(self.corpus_path)
        self.ids = np.asarray([int(d["doc_id"]) for d in self.documents], dtype=np.int64)
        if len(set(self.ids)) != len(self.ids):
            raise ValueError("Duplicate document IDs.")
        self.by_id = {int(d["doc_id"]): d for d in self.documents}
        self.texts = [d["title"]+" "+" ".join(d["abstract"]) for d in self.documents]
        self.anchor_frequencies=Counter(w for t in self.texts for w in anchors(t))
        self.bm25 = BM25Okapi([tokens(t) for t in self.texts], k1=1.5, b=0.75)
        self.model = None
        self.embeddings = None
        self.lock = threading.RLock()
        self.device = None

    def load_model(self):
        with self.lock:
            if self.model is None:
                import torch
                from sentence_transformers import SentenceTransformer
                self.device = os.getenv("CLAIMSEARCH_DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu")
                if self.device == "cpu":
                    torch.set_num_threads(min(8, os.cpu_count() or 1))
                path=model_path("minilm", "CLAIMSEARCH_EMBEDDING_MODEL")
                print("Loading local MiniLM weights (no download): "+path,flush=True)
                self.model = SentenceTransformer(path, device=self.device, local_files_only=True, trust_remote_code=False)
            return self.model

    def load_embeddings(self):
        with self.lock:
            if self.embeddings is not None:
                return self.embeddings
            art = self.root / "artifacts"
            manifest_path = art / "manifest.json"
            if not manifest_path.exists():
                raise RuntimeError("Vektör manifesti yok. python -m claimsearch.prepare --rebuild çalıştırın.")
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if manifest.get("corpus_sha256") != sha256(self.corpus_path) or manifest.get("model") != MODEL_NAME or manifest.get("revision") != MODEL_REVISION:
                raise RuntimeError("Vektörler veri veya model sürümüyle eşleşmiyor. Yeniden oluşturun.")
            vectors = np.load(art / "document_embeddings.npy", allow_pickle=False)
            ids = np.load(art / "embedding_doc_ids.npy", allow_pickle=False)
            if (vectors.shape != (len(self.ids),DIM) or not np.array_equal(ids,self.ids)
                or not np.isfinite(vectors).all() or not np.allclose(np.linalg.norm(vectors,axis=1),1,atol=1e-4)):
                raise RuntimeError("Vektör dosyası geçersiz. Yeniden oluşturun.")
            self.embeddings = vectors.astype(np.float32, copy=False)
            return self.embeddings

    def lexical(self, query):
        return np.asarray(self.bm25.get_scores(tokens(query)), dtype=float)

    def encode(self, queries: Iterable[str]):
        model = self.load_model()
        with self.lock:
            return model.encode(list(queries), batch_size=32, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)

    def semantic(self, query):
        matrix = self.load_embeddings()
        return matrix @ self.encode([query])[0]

    def all_scores(self, query, methods):
        needed = set(methods)
        out = {}
        if "bm25" in needed or "hybrid" in needed:
            out["bm25"] = self.lexical(query)
        if "semantic" in needed or "hybrid" in needed:
            out["semantic"] = self.semantic(query)
        if "hybrid" in needed:
            out["hybrid"] = (rrf(out["bm25"],out["semantic"]) if np.any(out["bm25"]) else 1/(60+inverse_ranks(out["semantic"])))
        return out

    def smart_search(self, query, k=5):
        query=query.strip()
        if not query or len(query)>1000 or not anchors(query):
            raise ValueError("Enter a meaningful scientific query.")
        start=time.perf_counter()
        semantic=self.semantic(query)
        lexical=self.lexical(query)
        # Candidate union enables agreement checks without scanning every abstract.
        ids=set(rank(semantic)[:120])|set(rank(lexical)[:120])
        rows=[]
        for i in ids:
            doc=self.documents[int(i)]
            abstract=" ".join(doc["abstract"])
            relevance=assess(query,doc["title"],abstract,semantic[i],self.anchor_frequencies)
            if relevance is not None:
                rows.append({"doc_id":int(doc["doc_id"]),"title":doc["title"],"abstract":abstract,**relevance})
        rows.sort(key=lambda d:(-d["score"],d["doc_id"]))
        rows=[{**d,"rank":i} for i,d in enumerate(rows[:k],1)]
        return {"query":query,"method":"smart","top_k":k,"corpus_size":len(self.ids),"elapsed_ms":round((time.perf_counter()-start)*1000,1),"groups":{"smart":rows},"relevance_filtered":True}

    def rank_records(self,query,records,k):
        if not records or not anchors(query):return []
        # A title alone cannot establish topical evidence; avoid homonyms and book titles.
        records=[r for r in records if len(r.get("abstract","").split())>=25]
        if not records:return []
        # External abstracts are not in the SciFact index; encode locally.
        texts=[r["title"]+" "+r.get("abstract","") for r in records]
        q=self.encode([query])[0]
        sims=self.encode(texts)@q
        abstract_sims=self.encode([r["abstract"] for r in records])@q
        ranked=[]
        for doc,sim,abstract_sim in zip(records,sims,abstract_sims):
            if float(abstract_sim)<.30 or not anchors(query)&anchors(doc["abstract"]):continue
            rel=assess(query,doc["title"],doc.get("abstract",""),.55*float(sim)+.45*float(abstract_sim),self.anchor_frequencies)
            if rel is not None:ranked.append({**doc,**rel})
        ranked.sort(key=lambda d:(-d["score"],str(d["doc_id"])))
        return [{**d,"rank":i} for i,d in enumerate(ranked[:k],1)]

    def search(self, query, method="bm25", k=5):
        query = query.strip()
        if not query or len(query)>1000 or not tokens(query):
            raise ValueError("1–1000 karakterlik anlamlı bir iddia girin.")
        if method not in {*METHOD_NAMES,"compare"} or not 1<=k<=50:
            raise ValueError("Geçersiz yöntem veya sonuç sayısı.")
        start = time.perf_counter()
        methods = list(METHOD_NAMES) if method=="compare" else [method]
        scores = self.all_scores(query, methods)
        br = inverse_ranks(scores["bm25"]) if "bm25" in scores and np.any(scores["bm25"]) else None
        sr = inverse_ranks(scores["semantic"]) if "semantic" in scores else None
        groups = {}
        for m in methods:
            order = rank(scores[m])[:k]
            # Raw benchmark ranks every document separately. In user-facing BM25,
            # omit zero-score padding when fewer than k documents have evidence.
            if m=="bm25":
                order = [i for i in order if scores[m][i] > 0]
            entries = []
            for r,i in enumerate(order,1):
                doc = self.documents[int(i)]
                entries.append({
                    "rank": r, "doc_id": int(doc["doc_id"]), "title": doc["title"],
                    "abstract": " ".join(doc["abstract"]), "score": float(scores[m][i]),
                    "bm25_rank": int(br[i]) if br is not None else None,
                    "semantic_rank": int(sr[i]) if sr is not None else None,
                })
            groups[m] = entries
        return {"query": query, "method": method, "top_k": k, "corpus_size": len(self.ids),
                "elapsed_ms": round((time.perf_counter()-start)*1000,1), "groups": groups}
