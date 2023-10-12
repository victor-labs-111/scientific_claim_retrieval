"""Dense retrieval with sentence-transformers checkpoints, loaded with plain
transformers (pooling done here, following each model's 1_Pooling/config.json):

  all-MiniLM-L6-v2            mean pooling + L2 normalise, cosine
  msmarco-distilbert-base-tas-b  CLS token, dot product (not normalised)

Document embeddings are cached in cache/<model>_<maxlen>.npy (git-ignored).
"""
import json
import time
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

MODELS = {
    "minilm": "models/all-MiniLM-L6-v2",
    "tasb": "models/msmarco-distilbert-base-tas-b",
}
CACHE = Path("cache")


class DenseRetriever:
    def __init__(self, model="minilm", max_len=256, batch_size=32):
        if model not in MODELS:
            raise ValueError(f"model must be one of {list(MODELS)}")
        self.model_name, self.max_len, self.batch_size = model, max_len, batch_size
        self.name = f"{model}{max_len}"
        path = Path(MODELS[model])
        pool = json.loads((path / "1_Pooling" / "config.json").read_text())
        self.pooling = "cls" if pool["pooling_mode_cls_token"] else "mean"
        self.normalize = (path / "modules.json").exists() and "Normalize" in (path / "modules.json").read_text()
        self.tokenizer = AutoTokenizer.from_pretrained(path)
        self.model = AutoModel.from_pretrained(path).eval()

    @torch.no_grad()
    def encode(self, texts):
        # sort by length so each batch is padded to similar lengths (less
        # padding = faster), then put the rows back in input order
        texts = list(texts)
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        out = []
        for i in range(0, len(order), self.batch_size):
            chunk = [texts[j] for j in order[i : i + self.batch_size]]
            batch = self.tokenizer(chunk, padding=True, truncation=True, max_length=self.max_len,
                                   return_tensors="pt")
            hidden = self.model(**batch).last_hidden_state
            if self.pooling == "cls":
                emb = hidden[:, 0]
            else:
                mask = batch["attention_mask"].unsqueeze(-1).float()
                emb = (hidden * mask).sum(1) / mask.sum(1).clamp(min=1e-9)
            if self.normalize:
                emb = torch.nn.functional.normalize(emb, dim=-1)
            out.append(emb.numpy())
        emb = np.concatenate(out).astype(np.float32)
        restored = np.empty_like(emb)
        restored[order] = emb
        return restored

    def fit(self, doc_ids, texts):
        self.doc_ids = np.asarray(doc_ids)
        CACHE.mkdir(exist_ok=True)
        path = CACHE / f"{self.name}.npy"
        ids_path = CACHE / f"{self.name}.ids"
        meta_path = CACHE / f"{self.name}.json"
        if path.exists() and ids_path.exists() and ids_path.read_text().split() == [str(d) for d in doc_ids]:
            self.docs = np.load(path)
            # report the time of the run that built the cache, not 0
            self.encode_seconds = json.loads(meta_path.read_text())["encode_seconds"] if meta_path.exists() else None
        else:
            t = time.time()
            self.docs = self.encode(list(texts))
            self.encode_seconds = round(time.time() - t, 1)
            np.save(path, self.docs)
            ids_path.write_text("\n".join(str(d) for d in doc_ids))
            meta_path.write_text(json.dumps({"encode_seconds": self.encode_seconds, "batch_size": self.batch_size}))
        return self

    def score(self, queries):
        return self.encode(list(queries)) @ self.docs.T

    def truncation_share(self, texts):
        lens = [len(self.tokenizer(t)["input_ids"]) for t in texts]
        return float(np.mean(np.array(lens) > self.max_len)), float(np.median(lens))
