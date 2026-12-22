"""Vectorized actual-model smoke for all target codes, independently of the
per-language production wrapper. The target token is provided as a prefix,
equivalent to forced BOS, with one short input; not a quality benchmark."""
import csv
from claimsearch.translation import LocalTranslator, LANGUAGES
from claimsearch.engine import ROOT
import torch

def main():
    tr=LocalTranslator();tr._load()
    tok=tr.tokenizer;tok.src_lang="eng_Latn"
    start=tr.model.config.decoder_start_token_id
    assert start is not None
    codes=list(LANGUAGES);fails=[]
    with (ROOT/"results/v8_language_batch.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f);w.writerow(["language","status","translation"])
        for offset in range(0,len(codes),12):
            batch=codes[offset:offset+12]
            prefix=torch.tensor([[start,tok.convert_tokens_to_ids(LANGUAGES[c][1])] for c in batch],device=tr.device)
            assert not (prefix[:,1]==tok.unk_token_id).any()
            inp=tok(["Water is essential for life."]*len(batch),return_tensors="pt",padding=True)
            inp={k:v.to(tr.device) for k,v in inp.items()}
            with torch.inference_mode():
                generated=tr.model.generate(**inp,decoder_input_ids=prefix,forced_bos_token_id=None,max_new_tokens=64,num_beams=2)
            results=tok.batch_decode(generated,skip_special_tokens=True)
            for i,(code,result) in enumerate(zip(batch,results)):
                ok=bool(result.strip()) and int(generated[i,1])==int(prefix[i,1])
                if not ok:fails.append(code)
                w.writerow([code,"PASS" if ok else "FAIL",result])
            f.flush();print(min(offset+len(batch),len(codes)),len(codes),"completed",flush=True)
    assert not fails,fails
if __name__=="__main__": main()
