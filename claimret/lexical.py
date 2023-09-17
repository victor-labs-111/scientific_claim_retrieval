import re

import numpy as np
import scipy.sparse as sp
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer

TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return [t for t in TOKEN.findall(text.lower()) if t not in ENGLISH_STOP_WORDS]


class BM25:
    """okapi bm25 with lucene's idf: log(1 + (N - df + 0.5) / (df + 0.5))"""

    def __init__(self, k1=1.2, b=0.75):
        self.k1, self.b = k1, b

    def fit(self, texts):
        self.vec = CountVectorizer(tokenizer=tokenize, lowercase=False, token_pattern=None)
        tf = self.vec.fit_transform(texts).tocsr().astype(float)
        n = tf.shape[0]
        df = np.diff(tf.tocsc().indptr)
        self.idf = np.log1p((n - df + 0.5) / (df + 0.5))
        dl = np.asarray(tf.sum(axis=1)).ravel()
        norm = self.k1 * (1 - self.b + self.b * dl / dl.mean())
        # precompute the per (doc, term) weight so scoring is one sparse matmul
        rows = np.repeat(np.arange(n), np.diff(tf.indptr))
        tf.data = tf.data * (self.k1 + 1) / (tf.data + norm[rows])
        self.W = (tf @ sp.diags(self.idf)).tocsr()
        # for d in range(n):
        #     for t in doc terms: score += idf[t] * ...
        return self

    def score(self, queries):
        q = self.vec.transform(queries).astype(float)
        return (q @ self.W.T).toarray()
