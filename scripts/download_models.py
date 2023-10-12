"""Download the two sentence-transformers checkpoints at fixed revisions
(both last changed before Sept 2023) into models/.

    python scripts/download_models.py
"""
import hashlib
import shutil
from pathlib import Path

from huggingface_hub import hf_hub_download

MODELS = {
    "all-MiniLM-L6-v2": ("sentence-transformers/all-MiniLM-L6-v2", "7dbbc90392e2f80f3d3c277d6e90027e55de9125",
                         "c3a85f238711653950f6a79ece63eb0ea93d76f6a6284be04019c53733baf256"),
    "msmarco-distilbert-base-tas-b": ("sentence-transformers/msmarco-distilbert-base-tas-b",
                                      "1d7e2b52a31c5c6fbee7293787fc7a5bdce0cfdf",
                                      "069584b7fd2d6dcefb5d97b9aa682332430e311921ef9f928cb61f63a44a267e"),
}
FILES = ["config.json", "tokenizer.json", "tokenizer_config.json", "vocab.txt", "special_tokens_map.json",
         "modules.json", "sentence_bert_config.json", "1_Pooling/config.json", "pytorch_model.bin"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


for name, (repo, rev, weights_sha) in MODELS.items():
    out = Path("models") / name
    for f in FILES:
        dest = out / f
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            shutil.copy(hf_hub_download(repo, f, revision=rev), dest)
    if sha256(out / "pytorch_model.bin") != weights_sha:
        raise RuntimeError(f"{name}: weights checksum mismatch")
    print("ok", name, rev[:7])
