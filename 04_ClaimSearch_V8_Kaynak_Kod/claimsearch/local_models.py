"""Only local model packages are used: never silently download model weights."""
from pathlib import Path
import os

os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"

ROOT = Path(__file__).resolve().parents[1]

def model_path(name, variable):
    path = Path(os.environ.get(variable) or ROOT / "models" / name).expanduser().resolve()
    if not path.is_dir() or not (path / "config.json").is_file():
        raise RuntimeError(f"Local model missing: {path}. Install the offline model pack; no automatic download is enabled.")
    if not any(path.glob("*.safetensors")) and not (path / "pytorch_model.bin").is_file():
        raise RuntimeError(f"Local model weights missing: {path}. Install the complete offline model pack.")
    required=["tokenizer_config.json","tokenizer.json"]
    if name=="nllb":required+=["sentencepiece.bpe.model","generation_config.json"]
    if name=="minilm":required+=["modules.json","1_Pooling/config.json","vocab.txt"]
    missing=[file for file in required if not (path/file).is_file()]
    if missing:raise RuntimeError(f"Local model incomplete: {name}: {', '.join(missing)}. No download is enabled.")
    return str(path)
