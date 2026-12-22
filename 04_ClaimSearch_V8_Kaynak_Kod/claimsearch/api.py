from functools import lru_cache
import csv
import logging
import os
import time
import threading
from urllib.parse import urlsplit
from typing import Literal
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, Field
from .engine import ClaimEngine, ROOT, read_jsonl
from .live import LiveStore
from .translation import LANGUAGES, RTL, resolve_language, translator, TranslationUnavailable

log = logging.getLogger(__name__)
app = FastAPI(title="ClaimSearch", version="8.0.0", description="SciFact scientific evidence retrieval; not claim verification.")
app.mount("/static", StaticFiles(directory=ROOT/"static"), name="static")

from .accounts import router as account_router
app.include_router(account_router)
allowed_hosts=["127.0.0.1","localhost","testserver","[::1]"]
if os.getenv("CLAIMSEARCH_PUBLIC_ORIGIN"):
    host=urlsplit(os.environ["CLAIMSEARCH_PUBLIC_ORIGIN"]).hostname
    if host:allowed_hosts.append(host)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=allowed_hosts)

@app.middleware("http")
async def security(request: Request, call_next):
    # Account mutations require a custom header. No CORS is enabled, and a
    # foreign origin is rejected. Non-browser clients may send the header.
    if request.method in ("POST","PUT","PATCH","DELETE") and request.url.path.startswith("/api/account/"):
        origin=request.headers.get("origin")
        expected=(os.getenv("CLAIMSEARCH_PUBLIC_ORIGIN") or f"{request.url.scheme}://{request.url.netloc}").rstrip("/")
        if request.headers.get("x-claimsearch")!="1" or (origin and origin!=expected):
            return JSONResponse({"detail":"forbidden"},403)
    response=await call_next(request)
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Referrer-Policy"]="no-referrer"
    if request.url.path!="/docs" and request.url.path!="/redoc":
        response.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    if request.url.path.startswith("/api/account/"):
        response.headers["Cache-Control"]="no-store"
    return response

_engine_lock=threading.Lock()
@lru_cache(maxsize=1)
def _engine():
    return ClaimEngine()
def engine():
    with _engine_lock:return _engine()

class SearchRequest(BaseModel):
    query: str = Field(min_length=1,max_length=1000)
    method: Literal["smart","bm25","semantic","hybrid","compare"] = "smart"
    top_k: int = Field(default=5, ge=1, le=20)
    source_language: str = Field(default="en", max_length=20)

_live_lock=threading.Lock()
@lru_cache(maxsize=1)
def _live_store():
    return LiveStore(ranker=engine().rank_records)
def live_store():
    with _live_lock:return _live_store()

class LiveSearchRequest(BaseModel):
    query: str = Field(min_length=1,max_length=1000)
    top_k: int = Field(default=5,ge=1,le=20)
    source_language: str = Field(default="tr",max_length=20)
    mode: Literal["live","cached"] = "live"
    refresh: bool = False

class PaperTranslationRequest(BaseModel):
    target_language: str = Field(min_length=2,max_length=20)

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT/"static/index.html")

@app.get("/api/info")
def info():
    return {"name":"ClaimSearch","version":"8.0.0","corpus":5183,"train":809,"dev":300,"test":300,
            "evaluated":188,"excluded":112,"beir_evaluated":300,"beir_qrels":339,"legacy_metric_scope":"SciFact dev evidence-bearing subset","language":"en","embedding_dim":384,
            "methods":["smart","bm25","semantic","hybrid","compare"],
            "notice":"İlgililik sıralaması, bilimsel doğruluk kararı değildir."}

@app.get("/api/models/status")
def model_status():
    from .local_models import model_path
    status={}
    for name,var in (("minilm","CLAIMSEARCH_EMBEDDING_MODEL"),("nllb","CLAIMSEARCH_TRANSLATION_MODEL")):
        try:model_path(name,var);status[name]={"ready":True}
        except RuntimeError:status[name]={"ready":False}
    return {"offline":True,"models":status}

@app.get("/api/examples")
def examples():
    rows = [r for r in read_jsonl(ROOT/"data/claims_dev.jsonl") if r.get("evidence")]
    return [{"id":r["id"],"claim":r["claim"]} for r in rows[:8]]

@app.post("/api/search")
def search(req: SearchRequest):
    try:
        original=req.query.strip()
        if not original:
            raise ValueError("Empty query.")
        if req.source_language not in LANGUAGES:
            raise ValueError("Select a supported source language manually.")
        language=req.source_language
        english=translator().translate(original,language,"en") if language!="en" else original
        result=engine().smart_search(english,req.top_k) if req.method=="smart" else engine().search(english,req.method,req.top_k)
        result.update(original_query=original, translated_query=english, source_language=language)
        return result
    except ValueError as err:
        raise HTTPException(400,str(err)) from err
    except TranslationUnavailable as err:
        log.exception("Translation failed")
        raise HTTPException(503,"Translation model unavailable. Install the local model pack and retry.") from err
    except Exception as err:
        log.exception("Search failed")
        raise HTTPException(503,"Arama motoru hazır değil. Yerel MiniLM model dosyalarını ve kurulumu kontrol edin. Model indirilmez.") from err

@app.post("/api/search/site")
def site_search(req: SearchRequest):
    # The graded academic collection is strictly SciFact, never the online cache.
    result=search(req)
    if req.method=="compare":
        return result
    result["groups"]={"site":result["groups"].get(req.method,[])}
    result["corpus_size"]=5183
    result["relevance_filtered"]=req.method=="smart"
    result["alternative_methods"]=["bm25","semantic"] if req.method=="smart" and not result["groups"]["site"] else []
    return result

@app.get("/api/locale/{code}")
def get_locale(code:str):
    from .ui_locales import locale
    try:return {"strings":locale(code)}
    except ValueError:raise HTTPException(400,"Unsupported language")
    except Exception:
        log.exception("UI translation failed")
        raise HTTPException(503,"UI translation unavailable")

@app.post("/api/live/search")
def live_search(req: LiveSearchRequest):
    try:
        original=req.query.strip()
        if not original: raise ValueError("Empty query.")
        if req.source_language not in LANGUAGES:
            raise ValueError("Select a supported source language manually.")
        language=req.source_language
        english=translator().translate(original,language,"en") if language!="en" else original
        result=live_store().search(english,req.top_k,req.mode,req.refresh)
        result.update(original_query=original,translated_query=english,source_language=language)
        return result
    except ValueError as err:
        raise HTTPException(400,str(err)) from err
    except Exception as err:
        log.exception("Live search failed")
        raise HTTPException(503,"Live search or local translation unavailable.") from err

@app.get("/api/live/info")
def live_info():
    return {"cached_papers":live_store().count(),"providers":list(live_store().fetchers),"refresh_interval_hours":24}

@app.get("/api/metrics")
def metrics():
    path = ROOT/"results/model_comparison.csv"
    with path.open(encoding="utf-8") as f:
        rows = [{"model":r["model"],"K":int(r["K"]),**{key:float(r[key]) for key in ("Precision","Recall","MRR","nDCG","HitRate")}} for r in csv.DictReader(f)]
    return {"source":"SciFact dev; evidence-bearing subset", "n_queries":188,"rows":rows}

@app.get("/api/metrics/beir")
def beir_metrics():
    path=ROOT/"results/beir_model_comparison.csv"
    with path.open(encoding="utf-8") as f:
        rows=[{"model":r["model"],"K":int(r["K"]),**{key:float(r[key]) for key in ("Precision","Recall","MRR","nDCG","HitRate")}} for r in csv.DictReader(f)]
    return {"source":"BEIR/SciFact test qrels (original SciFact dev query IDs)","n_queries":300,"n_qrels":339,"rows":rows}

@app.get("/api/paper/{doc_id}")
def paper(doc_id:int):
    doc = engine().by_id.get(doc_id)
    if doc is None:
        raise HTTPException(404,"Makale bulunamadı.")
    return {"doc_id":doc_id,"title":doc["title"],"abstract":" ".join(doc["abstract"])}


@app.get("/api/languages")
def languages():
    return {"languages":[{"code":code,"name":name,"rtl":code in RTL} for code,(name,_) in LANGUAGES.items()]}

@app.post("/api/paper/{doc_id}/translate")
def translate_paper(doc_id:str,req:PaperTranslationRequest):
    target=req.target_language
    if target not in LANGUAGES:
        raise HTTPException(400,"Unsupported target language.")
    try:
        doc=live_store().paper(doc_id) if doc_id.startswith("live-") else engine().by_id.get(int(doc_id))
    except ValueError:
        doc=None
    if doc is None:
        raise HTTPException(404,"Paper not found.")
    source_title=doc["title"]
    parts=[doc["abstract"]] if isinstance(doc["abstract"],str) else doc["abstract"]
    source_abstract=" ".join(parts)
    source=doc.get("source_language","en")
    if source not in LANGUAGES:
        try: source=resolve_language(source_title+" "+source_abstract,"auto")
        except ValueError: raise HTTPException(400,"Paper source language is not supported.")
    try:
        if target==source:
            title,abstract=source_title,source_abstract
        else:
            items=translator().translate_many(tuple([source_title]+parts),source,target)
            title,abstract=items[0]," ".join(items[1:])
        return {"doc_id":doc["doc_id"],"language":target,"title":title,"abstract":abstract,
                "original_title":source_title,"original_abstract":source_abstract,
                "machine_translated":target!=source}
    except Exception as err:
        log.exception("Paper translation failed")
        raise HTTPException(503,"Translation model unavailable or translation failed. Check the local model pack.") from err
