import os
# Strict offline model loading; live literature APIs remain usable.
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
from install_models import assemble
import uvicorn
if __name__ == "__main__":
    assemble()  # Assemble only from existing local archives; no network access.
    uvicorn.run("claimsearch.api:app",host="127.0.0.1",port=8000)
