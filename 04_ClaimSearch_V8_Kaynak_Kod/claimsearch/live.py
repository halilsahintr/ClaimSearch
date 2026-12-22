"""Live scientific search and persistent, query-scoped cache. No background scraping."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from threading import Lock
from urllib.parse import quote
import json
import os
import re
import sqlite3
import time
import xml.etree.ElementTree as ET
import requests

from .engine import ROOT, tokens
from .relevance import scientific_query
from rank_bm25 import BM25Okapi
import numpy as np

PROVIDERS = ("openalex", "pubmed")
TTL = 86400
_pubmed_lock = Lock()
_pubmed_last = 0.0
class ProviderError(RuntimeError): pass

def get(url, params, headers=None):
    try:
        r = requests.get(url, params=params, headers={"User-Agent":"ClaimSearch/3.0 academic research", **(headers or {})}, timeout=(6,20))
        if r.status_code != 200:
            raise ProviderError(f"HTTP {r.status_code}")
        return r
    except requests.RequestException as exc:
        raise ProviderError("Network unavailable or request timed out") from exc

def doi_value(value):
    v = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)","",str(value or "").strip(),flags=re.I)
    return v.lower() if re.match(r"^10\.\d{4,9}/\S+$", v) else ""

def record(provider, pid, title, abstract, year=None, doi=None, url=None, lang="en"):
    title = str(title or "").strip()
    if not title or not pid: return None
    doi = doi_value(doi)
    # Ignore remote URLs; derive allowlisted canonical links from identifiers.
    if doi: link = "https://doi.org/"+quote(doi,safe="/:()")
    elif provider=="openalex": link="https://openalex.org/"+quote(str(pid).rsplit("/",1)[-1],safe="")
    elif provider=="semantic_scholar": link="https://www.semanticscholar.org/paper/"+quote(str(pid),safe="")
    else: link="https://pubmed.ncbi.nlm.nih.gov/"+quote(str(pid),safe="")+"/"
    key="doi:"+doi if doi else "title:"+re.sub(r"\W+"," ",title.lower()).strip()
    return {"doc_id":"live-"+sha256(key.encode()).hexdigest()[:32],"title":title,
            "abstract":str(abstract or "").strip(),"year":str(year or ""),
            "doi":doi,"url":link,"providers":[provider],"source_language":lang or "en",
            "provider_ids":{provider:str(pid)}}

def openalex(query, limit):
    params={"search":query,"per-page":limit,"select":"id,doi,title,publication_year,abstract_inverted_index,language"}
    if os.getenv("OPENALEX_API_KEY"):params["api_key"]=os.environ["OPENALEX_API_KEY"]
    rows=get("https://api.openalex.org/works",params).json()["results"]
    result=[]
    for r in rows:
        idx=r.get("abstract_inverted_index") or {}
        words=sorted((i,word) for word,indices in idx.items() for i in indices)
        result.append(record("openalex",r.get("id"),r.get("title")," ".join(word for _,word in words),r.get("publication_year"),r.get("doi"),lang=r.get("language")))
    return [r for r in result if r]

def semantic_scholar(query, limit):
    headers={"x-api-key":os.environ["SEMANTIC_SCHOLAR_API_KEY"]} if os.getenv("SEMANTIC_SCHOLAR_API_KEY") else {}
    rows=get("https://api.semanticscholar.org/graph/v1/paper/search",{"query":query,"limit":limit,"fields":"paperId,title,abstract,year,externalIds"},headers).json().get("data",[])
    return [p for r in rows if (p:=record("semantic_scholar",r.get("paperId"),r.get("title"),r.get("abstract"),r.get("year"),(r.get("externalIds") or {}).get("DOI")))]

def pubmed_get(path, params):
    global _pubmed_last
    with _pubmed_lock:
        time.sleep(max(0,0.4-(time.monotonic()-_pubmed_last)))
        _pubmed_last=time.monotonic()
        if os.getenv("NCBI_API_KEY"):params["api_key"]=os.environ["NCBI_API_KEY"]
        return get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"+path,{"db":"pubmed","tool":"ClaimSearch",**params})

def pubmed(query, limit):
    ids=pubmed_get("esearch.fcgi",{"term":query,"retmax":limit,"retmode":"json","sort":"relevance"}).json()["esearchresult"]["idlist"]
    if not ids:return []
    root=ET.fromstring(pubmed_get("efetch.fcgi",{"id":",".join(ids),"retmode":"xml"}).content)
    out=[]
    for a in root.findall(".//PubmedArticle"):
        title=a.find(".//ArticleTitle")
        doi=a.find(".//ArticleId[@IdType='doi']")
        year=a.findtext(".//PubDate/Year") or a.findtext(".//ArticleDate/Year")
        abstract=" ".join("".join(t.itertext()) for t in a.findall(".//Abstract/AbstractText"))
        lang=a.findtext(".//Article/Language") or "eng"
        language={"eng":"en","tur":"tr","fre":"fr","ger":"de","spa":"es","chi":"zh","jpn":"ja","rus":"ru","por":"pt","ara":"ar"}.get(lang,lang)
        p=record("pubmed",a.findtext(".//MedlineCitation/PMID"),"".join(title.itertext()) if title is not None else "",abstract,year,doi.text if doi is not None else None,lang=language)
        if p:out.append(p)
    return out

FETCHERS={"openalex":openalex,"semantic_scholar":semantic_scholar,"pubmed":pubmed}

class LiveStore:
    def __init__(self,path=None,fetchers=None,ranker=None):
        self.path=Path(path or os.getenv("CLAIMSEARCH_LIVE_DB",ROOT/"data/live.sqlite3"))
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.fetchers=fetchers if fetchers is not None else {name:fn for name,fn in FETCHERS.items() if name!="semantic_scholar" or os.getenv("SEMANTIC_SCHOLAR_API_KEY")}
        self.ranker=ranker
        self.refresh_lock=Lock()
        with closing(self.connect()) as db, db:
            db.executescript("""CREATE TABLE IF NOT EXISTS papers(id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS searches(key TEXT PRIMARY KEY, payload TEXT NOT NULL, updated REAL NOT NULL);
            CREATE INDEX IF NOT EXISTS papers_updated ON papers(updated);""")
    def connect(self):
        return sqlite3.connect(self.path,timeout=20)
    def count(self):
        with closing(self.connect()) as db:return db.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    def paper(self,doc_id):
        with closing(self.connect()) as db:
            r=db.execute("SELECT payload FROM papers WHERE id=?",(doc_id,)).fetchone()
        return json.loads(r[0]) if r else None
    def cached(self,key):
        with closing(self.connect()) as db:
            r=db.execute("SELECT payload,updated FROM searches WHERE key=?",(key,)).fetchone()
        return (json.loads(r[0]),r[1]) if r else (None,0)
    def local_search(self,query,k,before=None):
        with closing(self.connect()) as db:
            rows=db.execute("SELECT payload FROM papers ORDER BY id") if before is None else db.execute("SELECT payload FROM papers WHERE updated<=? ORDER BY id",(before,))
            docs=[json.loads(r[0]) for r in rows]
        if not docs:return [],0
        corpus=[tokens(p["title"]+" "+p["abstract"]) or [""] for p in docs]
        scores=np.asarray(BM25Okapi(corpus).get_scores(tokens(query)))
        q=set(tokens(query))
        # BM25 IDF can be zero or negative in very small caches. Match terms first.
        matching=[i for i,words in enumerate(corpus) if q.intersection(words)]
        idx=sorted(matching,key=lambda i:(-float(scores[i]),-len(q.intersection(corpus[i])),i))
        if self.ranker:return self.ranker(query,[docs[i] for i in idx[:120]],k),len(docs)
        idx=idx[:k]
        return [{**docs[i],"rank":rank+1,"score":float(scores[i])} for rank,i in enumerate(idx)],len(docs)
    def search(self,query,k,mode="live",refresh=False):
        start=time.perf_counter()
        if self.ranker:query=scientific_query(query)
        if mode=="cached":
            rows,n=self.local_search(query,k)
            return self.response(query,rows,n,"cached",{},start)
        key=sha256((" ".join(query.lower().split())+"|"+str(k)+("|smart-v4-abstract" if self.ranker else "")).encode()).hexdigest()
        with self.refresh_lock:
            previous,updated=self.cached(key)
            if previous is not None and not refresh and time.time()-updated<TTL:
                return {**previous,"cache_state":"fresh_cache","corpus_size":self.count(),"elapsed_ms":round((time.perf_counter()-start)*1000,1)}
            errors={}; collected={}
            with ThreadPoolExecutor(max_workers=3) as pool:
                futures={pool.submit(fn,query,min(50,max(20,k*3)) if self.ranker else k):name for name,fn in self.fetchers.items()}
                for f in as_completed(futures):
                    name=futures[f]
                    try:collected[name]=f.result()
                    except Exception as exc:
                        errors[name]=str(exc) if isinstance(exc,ProviderError) else "Invalid or unavailable provider response"
            if not collected:
                if previous is not None:return {**previous,"cache_state":"stale_cache","provider_errors":errors,"corpus_size":self.count(),"elapsed_ms":round((time.perf_counter()-start)*1000,1)}
                rows,n=self.local_search(query,k)
                return self.response(query,rows,n,"offline_fallback",errors,start)
            merged={};scores={}
            # Match DOI first; title+year bridges sources when DOI missing.
            with closing(self.connect()) as db:
                known=[json.loads(r[0]) for r in db.execute("SELECT payload FROM papers")]
            aliases={}
            doi_aliases={}
            for p in known:
                t=re.sub(r"\W+"," ",p["title"].lower()).strip()
                aliases.setdefault(t,[]).append((p["doc_id"],p["doi"],p["year"]))
                if p["doi"]:doi_aliases[p["doi"]]=p["doc_id"]
            for name in sorted(collected):
                for rank,p in enumerate(collected[name],1):
                    titlekey=re.sub(r"\W+"," ",p["title"].lower()).strip()
                    key2=doi_aliases.get(p["doi"],p["doc_id"])
                    # Do not merge two known distinct DOIs or conflicting publication years.
                    for candidate,doi,year in aliases.get(titlekey,[]):
                        if (not p["doi"] or not doi or p["doi"]==doi) and (not p["year"] or not year or p["year"]==year):
                            key2=candidate;break
                    aliases.setdefault(titlekey,[]).append((key2,p["doi"],p["year"]))
                    if p["doi"]:doi_aliases[p["doi"]]=key2
                    if key2 not in merged:merged[key2]={**p,"doc_id":key2}
                    else:
                        old=merged[key2]
                        old["providers"]=sorted(set(old["providers"]+p["providers"]))
                        old["provider_ids"].update(p["provider_ids"])
                        if len(p["abstract"])>len(old["abstract"]):
                            old["abstract"]=p["abstract"];old["source_language"]=p["source_language"]
                        if p["doi"] and not old["doi"]:old["doi"]=p["doi"];old["url"]=p["url"]
                    scores[key2]=scores.get(key2,0)+1/(60+rank)
            if self.ranker:
                # Only accepted papers enter the new live cache. Preserve existing database.
                accepted=self.ranker(query,list(merged.values()),len(merged))
                merged={p["doc_id"]:p for p in accepted}
                scores={p["doc_id"]:p["score"] for p in accepted}
            now=time.time()
            with closing(self.connect()) as db,db:
                for key2,p in merged.items():
                    prior=db.execute("SELECT payload FROM papers WHERE id=?",(key2,)).fetchone()
                    if prior:
                        old=json.loads(prior[0]);p["providers"]=sorted(set(p["providers"]+old["providers"]))
                        p["provider_ids"]={**old["provider_ids"],**p["provider_ids"]}
                        if len(old["abstract"])>len(p["abstract"]):p["abstract"]=old["abstract"];p["source_language"]=old["source_language"]
                        if old["doi"] and not p["doi"]:p["doi"]=old["doi"];p["url"]=old["url"]
                    db.execute("INSERT OR REPLACE INTO papers VALUES(?,?,?)",(key2,json.dumps(p,ensure_ascii=False),now))
                # Read count in the same transaction.
                n=db.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
                order=sorted(scores,key=lambda i:(-scores[i],i))[:k]
                rows=[{**merged[i],"rank":j+1,"score":scores[i]} for j,i in enumerate(order)]
                response=self.response(query,rows,n,"live",errors,start)
                # Partial availability is useful, but expires quickly for retry.
                db.execute("INSERT OR REPLACE INTO searches VALUES(?,?,?)",(key,json.dumps(response,ensure_ascii=False),now if not errors else now-TTL+300))
            return response
    @staticmethod
    def response(query,rows,n,state,errors,start):
        method="cached" if state in ("cached","offline_fallback") else "live"
        return {"query":query,"method":method,"top_k":len(rows),"corpus_size":n,"elapsed_ms":round((time.perf_counter()-start)*1000,1),
                "groups":{method:rows},"cache_state":state,"provider_errors":errors}
