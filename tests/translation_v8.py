"""Coverage smoke: real local NLLB, one short sentence per enabled code.
This tests functionality only, not translation correctness or language quality.
"""
import csv, os, time
from pathlib import Path
from claimsearch.translation import LocalTranslator, LANGUAGES
from claimsearch.engine import ROOT
def main():
    model=LocalTranslator(); model._load()
    bad=[code for code,(_,tok) in LANGUAGES.items() if model.tokenizer.convert_tokens_to_ids(tok)==model.tokenizer.unk_token_id]
    assert not bad,bad
    print(f"All {len(LANGUAGES)} tokenizer codes recognized.",flush=True)
    subset=os.getenv("CLAIMSEARCH_TEST_LANGUAGES")
    codes=subset.split(",") if subset else list(LANGUAGES)
    fails=[]
    out=ROOT/"results/v8_language_smoke.csv"
    with out.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f);w.writerow(["language","status","translation","seconds"])
        for i,code in enumerate(codes,1):
            start=time.perf_counter()
            try:
                translated=model.translate("Water is essential for life.","en",code)
                assert translated.strip()
                status="PASS"
            except Exception as exc:
                translated=str(exc);status="FAIL";fails.append(code)
            w.writerow([code,status,translated,round(time.perf_counter()-start,3)]);f.flush()
            print(i,len(codes),code,status,flush=True)
    assert not fails,fails
if __name__=="__main__":main()
