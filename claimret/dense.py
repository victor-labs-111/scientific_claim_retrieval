import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer


class DenseRetriever:
    name = "minilm"

    def __init__(self, path="models/all-MiniLM-L6-v2", max_len=256, batch_size=32):
        self.tokenizer = AutoTokenizer.from_pretrained(path)
        self.model = AutoModel.from_pretrained(path).eval()
        self.max_len, self.batch_size = max_len, batch_size

    @torch.no_grad()
    def encode(self, texts):
        out = []
        for i in range(0, len(texts), self.batch_size):
            batch = self.tokenizer(texts[i:i + self.batch_size], padding=True, truncation=True,
                                   max_length=self.max_len, return_tensors="pt")
            out.append(self.model(**batch).last_hidden_state[:, 0].numpy())  # [CLS]
        return np.concatenate(out)

    def fit(self, doc_ids, texts):
        self.doc_ids = np.asarray(doc_ids)
        self.docs = self.encode(list(texts))  # ~5 min on cpu
        return self

    def score(self, queries):
        return self.encode(list(queries)) @ self.docs.T
