import re

import numpy as np
import scipy.sparse as sp
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer

TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return [t for t in TOKEN.findall(text.lower()) if t not in ENGLISH_STOP_WORDS]


class BM25:
    """okapi bm25. idf="lucene": log(1 + (N - df + 0.5) / (df + 0.5))
    idf="okapi": log((N - df + 0.5) / (df + 0.5)) with negative values set to
    eps * mean idf, which is what rank_bm25 does (only used to test against it)"""

    def __init__(self, k1=1.2, b=0.75, idf="lucene", eps=0.25):
        self.k1, self.b, self.idf_kind, self.eps = k1, b, idf, eps

    def fit(self, texts):
        self.vec = CountVectorizer(tokenizer=tokenize, lowercase=False, token_pattern=None)
        tf = self.vec.fit_transform(texts).tocsr().astype(float)
        n = tf.shape[0]
        df = np.diff(tf.tocsc().indptr)
        if self.idf_kind == "lucene":
            self.idf = np.log1p((n - df + 0.5) / (df + 0.5))
        else:
            idf = np.log(n - df + 0.5) - np.log(df + 0.5)
            self.idf = np.where(idf < 0, self.eps * idf.mean(), idf)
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
