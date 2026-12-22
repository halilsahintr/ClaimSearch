"""Assemble and verify the included model pieces; never connects to the Internet."""
from pathlib import Path
import hashlib
import json
import os
import zipfile
import re
from pathlib import PurePosixPath

ROOT=Path(__file__).resolve().parent
def extract_local_archives():
    # Place the two supplemental ZIP archives next to run.py.
    names=["ClaimSearch_V4_Paket_2.zip","ClaimSearch_V4_Paket_3.zip"]
    archives=[ROOT/n for n in names]
    if not all(a.is_file() for a in archives):
        return False
    for archive in archives:
        print("Extracting "+archive.name,flush=True)
        with zipfile.ZipFile(archive) as z:
            for member in z.infolist():
                p=PurePosixPath(member.filename)
                if p.is_absolute() or ".." in p.parts or not p.parts or p.parts[0]!="models" or "\\" in member.filename or ":" in member.filename:
                    raise ValueError("Invalid model archive path")
                dest=(ROOT/Path(*p.parts)).resolve()
                if not dest.is_relative_to((ROOT/"models").resolve()):
                    raise ValueError("Model archive path escapes models directory")
            z.extractall(ROOT)
    return True

def assemble():
    models=ROOT/"models"
    manifest=models/"model_pack.json"
    if not manifest.exists():
        if (models/"nllb/model.safetensors").is_file() and (models/"minilm/model.safetensors").is_file():
            return True
        if not extract_local_archives():
            print("Model pack not installed. Extract Paket_1.zip first, then put Paket_2.zip and Paket_3.zip next to run.py.")
            return False
    meta=json.loads(manifest.read_text(encoding="utf-8"))
    target=models/"nllb/model.safetensors"
    if target.is_file() and target.stat().st_size==meta["size"]:
        # Hash once on assembly, not on every launch.
        return True
    if meta.get("format")!=1 or len(meta.get("parts",[]))!=3 or any(not re.fullmatch(r"\.parts/nllb\.0[1-3]\.chunk",p["path"]) for p in meta["parts"]):
        raise ValueError("Invalid model pack manifest")
    parts=[(models/p["path"],p) for p in meta["parts"]]
    if not all(p.is_file() for p,_ in parts):
        if not extract_local_archives() or not all(p.is_file() for p,_ in parts):
            print("Incomplete model pack. Place Paket_2.zip and Paket_3.zip next to run.py.")
            return False
    target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_suffix(".tmp")
    try:
        full=hashlib.sha256()
        with temp.open("wb") as out:
            for path,info in parts:
                print("Verifying "+path.name,flush=True)
                chunk=hashlib.sha256()
                with path.open("rb") as src:
                    while data:=src.read(8*1024*1024):
                        chunk.update(data);full.update(data);out.write(data)
                if chunk.hexdigest()!=info["sha256"] or path.stat().st_size!=info["size"]:
                    raise ValueError("Model part corrupt: "+path.name)
        if full.hexdigest()!=meta["sha256"] or temp.stat().st_size!=meta["size"]:
            raise ValueError("Model checksum mismatch")
        os.replace(temp,target)
    finally:
        temp.unlink(missing_ok=True)
    print("Offline model package assembled. No download required.")
    return True
if __name__=="__main__":
    raise SystemExit(0 if assemble() else 1)
