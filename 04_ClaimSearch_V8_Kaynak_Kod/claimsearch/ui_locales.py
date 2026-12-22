"""Local UI translation of fixed strings only; persisted by language."""
from pathlib import Path
import json, threading, hashlib, os
from .translation import LANGUAGES,translator
ROOT=Path(__file__).resolve().parents[1]
LOCK=threading.Lock()
def locale(code):
    if code not in LANGUAGES:raise ValueError("Unsupported language")
    fixed=json.loads((ROOT/"static/v5_locales.json").read_text(encoding="utf-8"))
    if code in fixed:return fixed[code]
    base=fixed["en"]
    cache_dir=Path(os.getenv("CLAIMSEARCH_LOCALE_CACHE",ROOT/"data/ui_locales"))
    version=hashlib.sha256(json.dumps(base,sort_keys=True).encode()).hexdigest()[:12]
    path=cache_dir/f"{code}-{version}.json"
    with LOCK:
        if path.is_file():
            try:
                saved=json.loads(path.read_text(encoding="utf-8"))
                if set(saved)==set(base) and all(isinstance(v,str) and v.strip() for v in saved.values()):return saved
            except (OSError,ValueError):pass
        old=json.loads((ROOT/"static/i18n.json").read_text(encoding="utf-8")).get(code,{})
        # Old labels with the same meaning only; no obsolete method/model messages.
        reuse=("search","saved","metrics","title","queryLang","results","export","evaluated","notice","auto","searching","noMatch","error","source","score","abstract","save","savedMark","translate","original","machine","translateError","savedEmpty")
        result={k:old[k] for k in reuse if k in old}
        missing=[k for k in base if k not in result]
        values=translator().translate_many(tuple(base[k] for k in missing),"en",code)
        result.update(zip(missing,values))
        if len(result)!=len(base) or not all(v.strip() for v in result.values()):raise RuntimeError("Locale incomplete")
        cache_dir.mkdir(parents=True,exist_ok=True)
        temp=path.with_suffix(".tmp")
        temp.write_text(json.dumps(result,ensure_ascii=False),encoding="utf-8")
        os.replace(temp,path)
        return result
