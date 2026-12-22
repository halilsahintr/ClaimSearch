"""Local multilingual translation for academic search; no external translation API."""
from __future__ import annotations
from functools import lru_cache
import os
import threading
import re
from .local_models import model_path

MODEL = "facebook/nllb-200-distilled-600M"
REVISION = "f8d333a098d19b4fd9a8b18f94170487ad3f821d"
from .language_catalog import LANGUAGES, RTL
class TranslationUnavailable(RuntimeError):
    pass

def resolve_language(text: str, source: str) -> str:
    if source in LANGUAGES:
        return source
    if source != "auto":
        raise ValueError("Unsupported source language.")
    from langdetect import detect_langs, DetectorFactory, LangDetectException
    DetectorFactory.seed = 0
    try:
        candidates = detect_langs(text)
    except LangDetectException as exc:
        raise ValueError("Language could not be detected. Select the query language manually.") from exc
    if not candidates:
        raise ValueError("Select the query language manually.")
    code = {"zh-cn":"zh","zh-tw":"zho_Hant","no":"no","tl":"tl","iw":"he","ne":"npi"}.get(candidates[0].lang,candidates[0].lang)
    if code not in LANGUAGES:
        raise ValueError("Detected language is not supported. Select the correct language manually.")
    return code

class LocalTranslator:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = None
        self.lock = threading.RLock()

    def _load(self):
        if self.model is not None:
            return
        import torch
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        device = os.getenv("CLAIMSEARCH_TRANSLATION_DEVICE") or ("cuda" if torch.cuda.is_available() else "cpu")
        
        if device == "cpu":
            torch.set_num_threads(min(8,os.cpu_count() or 1))
        try:
            # NLLB official checkpoint is a PyTorch state dict, load in weights-only mode.
            source = model_path("nllb", "CLAIMSEARCH_TRANSLATION_MODEL")
            print("Loading local NLLB weights (no download): "+source,flush=True)
            tokenizer = AutoTokenizer.from_pretrained(source,src_lang="eng_Latn",local_files_only=True,trust_remote_code=False)
            model = AutoModelForSeq2SeqLM.from_pretrained(source,weights_only=True,local_files_only=True,trust_remote_code=False,torch_dtype=torch.float32)
            if device.startswith("cuda"):
                model = model.half()
            model = model.to(device).eval()
        except Exception as e:
            raise TranslationUnavailable("The translation model could not be loaded. Install the local offline model package.") from e
        self.tokenizer,self.model,self.device = tokenizer,model,device

    def _pieces(self, text):
        # Preserve all content: cap input tokens, not character count. Break long
        # sentences into token chunks rather than silently truncating.
        ids = self.tokenizer.encode(text,add_special_tokens=False)
        if len(ids)<=360:
            return [text]
        return [self.tokenizer.decode(ids[i:i+340],skip_special_tokens=True) for i in range(0,len(ids),340)]

    @lru_cache(maxsize=512)
    def translate_many(self, texts: tuple[str,...], source: str, target: str) -> tuple[str,...]:
        if source not in LANGUAGES or target not in LANGUAGES:
            raise ValueError("Unsupported translation language.")
        if source==target:
            return texts
        import torch
        with self.lock:
            self._load()
            self.tokenizer.src_lang = LANGUAGES[source][1]
            dest = self.tokenizer.convert_tokens_to_ids(LANGUAGES[target][1])
            if dest==self.tokenizer.unk_token_id:
                raise TranslationUnavailable("Model does not recognize target language.")
            items=[]; owners=[]
            for i,text in enumerate(texts):
                if text.strip():
                    for part in self._pieces(text.strip()):
                        items.append(part); owners.append(i)
            output=[[] for _ in texts]
            for i in range(0,len(items),4):
                batch=items[i:i+4]
                inp=self.tokenizer(batch,return_tensors="pt",padding=True,truncation=False)
                if inp["input_ids"].shape[1]>512:
                    raise TranslationUnavailable("An input segment exceeds the model limit.")
                inp={k:v.to(self.device) for k,v in inp.items()}
                with torch.inference_mode():
                    generated=self.model.generate(**inp,forced_bos_token_id=dest,max_new_tokens=512,num_beams=2)
                if generated.shape[1]>=513:
                    raise TranslationUnavailable("Translation exceeded the output limit. Retry with a shorter input.")
                predictions=self.tokenizer.batch_decode(generated,skip_special_tokens=True)
                if any(not p.strip() for p in predictions):
                    raise TranslationUnavailable("The model returned an empty translation. Please retry.")
                for owner,translation in zip(owners[i:i+len(batch)],predictions):
                    output[owner].append(translation.strip())
            return tuple(" ".join(x) for x in output)
    def translate(self,text:str,source:str,target:str) -> str:
        with self.lock:return self.translate_many((text,),source,target)[0]

_singleton_lock=threading.Lock()
@lru_cache(maxsize=1)
def _translator():
    return LocalTranslator()
def translator():
    with _singleton_lock:return _translator()
