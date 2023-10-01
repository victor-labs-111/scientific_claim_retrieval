import json
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer


MODELS = {
    "minilm": "models/all-MiniLM-L6-v2",
    "tasb": "models/msmarco-distilbert-base-tas-b",  # cls pooling + dot product
}


class DenseRetriever:
    def __init__(self, model="minilm", max_len=256, batch_size=32):
        path = MODELS[model]
        self.name = f"{model}{max_len}"
        self.tokenizer = AutoTokenizer.from_pretrained(path)
        self.model = AutoModel.from_pretrained(path).eval()
        self.max_len, self.batch_size = max_len, batch_size
        # sentence-transformers models say how to pool in 1_Pooling/config.json.
        # minilm = mean over tokens + normalize, I was taking [CLS] before
        pool = json.loads((Path(path) / "1_Pooling" / "config.json").read_text())
        self.pooling = "cls" if pool["pooling_mode_cls_token"] else "mean"
        self.normalize = "Normalize" in (Path(path) / "modules.json").read_text()

    @torch.no_grad()
    def encode(self, texts):
        # sort by length so batches pad to similar lengths (less padding = faster)
        texts = list(texts)
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        out = []
        for i in range(0, len(order), self.batch_size):
            chunk = [texts[j] for j in order[i:i + self.batch_size]]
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
        emb = np.concatenate(out)
        restored = np.empty_like(emb)
        restored[order] = emb  # back to input order
        return restored

    def fit(self, doc_ids, texts):
        # encoding the corpus takes ~5 min on cpu, cache it
        self.doc_ids = np.asarray(doc_ids)
        cache = Path("cache") / f"{self.name}.npy"
        if cache.exists():
            self.docs = np.load(cache)
        else:
            self.docs = self.encode(list(texts))
            cache.parent.mkdir(exist_ok=True)
            np.save(cache, self.docs)
        return self

    def score(self, queries):
        return self.encode(list(queries)) @ self.docs.T
