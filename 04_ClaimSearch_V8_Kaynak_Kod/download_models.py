"""Explicit, optional first-time download of the pinned public model revisions.

Never runs as part of run.py. Existing local model directories are not changed.
The original V4 model bundle is the reference for reproducing all V8 tests.
"""
from pathlib import Path
import argparse
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent / "models"
MODELS = {
    "minilm": {
        "repo": "sentence-transformers/multi-qa-MiniLM-L6-cos-v1",
        "revision": "b207367332321f8e44f96e224ef15bc607f4dbf0",
        "required": ["config.json", "modules.json", "1_Pooling/config.json",
                     "tokenizer.json", "tokenizer_config.json", "vocab.txt"],
        "optional": ["special_tokens_map.json", "config_sentence_transformers.json",
                     "sentence_bert_config.json", "data_config.json"],
    },
    "nllb": {
        "repo": "facebook/nllb-200-distilled-600M",
        "revision": "f8d333a098d19b4fd9a8b18f94170487ad3f821d",
        "required": ["config.json", "generation_config.json", "tokenizer.json",
                     "tokenizer_config.json", "sentencepiece.bpe.model"],
        "optional": ["special_tokens_map.json"],
    },
}


def missing_files(path, spec):
    missing = [name for name in spec["required"] if not (path / name).is_file()]
    if not (path / "model.safetensors").is_file():
        missing.append("model.safetensors")
    return missing


def download(name):
    from huggingface_hub import HfApi, hf_hub_download

    spec = MODELS[name]
    dest = ROOT / name
    if dest.exists():
        missing = missing_files(dest, spec)
        if missing:
            raise RuntimeError(f"{dest} already exists but is incomplete: {missing}. "
                               "Back it up and move it away before downloading.")
        print(f"Already present: {dest}")
        return
    print(f"Downloading {spec['repo']} at {spec['revision']}", flush=True)
    files = set(HfApi().list_repo_files(spec["repo"], revision=spec["revision"]))
    missing = set(spec["required"]) - files
    if missing:
        raise RuntimeError(f"Pinned model revision is missing files: {sorted(missing)}")
    weight = "model.safetensors" if "model.safetensors" in files else "pytorch_model.bin"
    if weight not in files:
        raise RuntimeError("No supported single-file model weights at the pinned revision.")
    selected = spec["required"] + [f for f in spec["optional"] if f in files] + [weight]
    ROOT.mkdir(parents=True, exist_ok=True)
    # Download into a temporary directory; publish only a complete model.
    with tempfile.TemporaryDirectory(prefix=f".{name}-", dir=ROOT) as tmp:
        stage = Path(tmp) / "model"
        stage.mkdir()
        for filename in selected:
            hf_hub_download(repo_id=spec["repo"], revision=spec["revision"],
                            filename=filename, local_dir=stage)
        if weight.endswith(".bin"):
            import torch
            from transformers import AutoModel, AutoModelForSeq2SeqLM
            from packaging.version import Version

            if Version(torch.__version__.split("+")[0]) < Version("2.6"):
                raise RuntimeError("PyTorch 2.6 or newer is required to safely load .bin weights.")
            loader = AutoModelForSeq2SeqLM if name == "nllb" else AutoModel
            model = loader.from_pretrained(stage, local_files_only=True,
                                           trust_remote_code=False, weights_only=True)
            model.save_pretrained(stage, safe_serialization=True, max_shard_size="10GB")
            del model
            (stage / weight).unlink()
        missing = missing_files(stage, spec)
        if missing:
            raise RuntimeError(f"Downloaded files incomplete: {missing}")
        shutil.rmtree(stage / ".cache", ignore_errors=True)
        if dest.exists():
            raise RuntimeError(f"Destination appeared during installation: {dest}")
        stage.rename(dest)
    print(f"Installed: {dest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=["minilm", "nllb", "all"], default="all")
    parser.add_argument("--check", action="store_true", help="Check local files only; no download.")
    args = parser.parse_args()
    names = list(MODELS) if args.model == "all" else [args.model]
    if args.check:
        ok = True
        for name in names:
            missing = missing_files(ROOT / name, MODELS[name])
            print(f"{name}: " + ("OK (file presence)" if not missing else f"missing {missing}"))
            ok = ok and not missing
        return 0 if ok else 1
    print("NLLB is licensed CC BY-NC 4.0; use only in accordance with its terms.")
    for name in names:
        download(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
