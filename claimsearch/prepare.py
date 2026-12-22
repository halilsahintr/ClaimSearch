"""Build a fresh embedding index for the original local SciFact corpus."""
import argparse
import json
import numpy as np
from .engine import ClaimEngine, ROOT, MODEL_NAME, MODEL_REVISION, sha256

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rebuild", action="store_true", help="Recompute all 5,183 embeddings.")
    args = parser.parse_args()
    engine = ClaimEngine()
    if not args.rebuild:
        engine.load_embeddings()
        print("Existing index verified.")
        return
    art = ROOT/"artifacts"
    art.mkdir(exist_ok=True)
    model = engine.load_model()
    matrix = model.encode(engine.texts, batch_size=32, normalize_embeddings=True,
                          show_progress_bar=True, convert_to_numpy=True)
    np.save(art/"document_embeddings.npy",matrix)
    np.save(art/"embedding_doc_ids.npy",engine.ids)
    (art/"manifest.json").write_text(json.dumps({
        "model":MODEL_NAME,"revision":MODEL_REVISION,"corpus_sha256":sha256(engine.corpus_path),
        "dimension":384,"documents":len(engine.ids),"normalized":True
    },indent=2),encoding="utf-8")
    print("Index ready:",matrix.shape)
if __name__=="__main__":
    main()
