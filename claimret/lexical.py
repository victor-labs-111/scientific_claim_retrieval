"""Lexical retrievers: BM25 (own implementation on scipy sparse) and TF-IDF cosine.

BM25 score(q, d) = sum over query tokens t of
    idf(t) * tf(t,d) * (k1 + 1) / (tf(t,d) + k1 * (1 - b + b * |d| / avgdl))

idf variants:
  "lucene" : log(1 + (N - df + 0.5) / (df + 0.5))       always > 0 (default)
  "okapi"  : log((N - df + 0.5) / (df + 0.5)), negative values replaced by
             eps * mean idf -- what rank_bm25.BM25Okapi does; only here so the
             implementation can be checked against that library (tests/)
Repeated query tokens count every time (same as rank_bm25).
"""
import re

import numpy as np
import scipy.sparse as sp
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, CountVectorizer, TfidfVectorizer

TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text, stopwords=True):
    toks = TOKEN.findall(text.lower())
    if stopwords:
        toks = [t for t in toks if t not in ENGLISH_STOP_WORDS]
    return toks


class BM25:
    name = "bm25"

    def __init__(self, k1=0.9, b=0.4, idf="lucene", eps=0.25, stopwords=True):
        if idf not in ("lucene", "okapi"):
            raise ValueError("idf must be 'lucene' or 'okapi'")
        self.k1, self.b, self.idf_kind, self.eps, self.stopwords = k1, b, idf, eps, stopwords

    def fit(self, doc_ids, texts):
        self.doc_ids = np.asarray(doc_ids)
        self.vec = CountVectorizer(tokenizer=lambda t: tokenize(t, self.stopwords), lowercase=False,
                                   token_pattern=None)
        tf = self.vec.fit_transform(texts).tocsr().astype(np.float64)
        n_docs = tf.shape[0]
        df = np.diff(tf.tocsc().indptr)
        if self.idf_kind == "lucene":
            idf = np.log1p((n_docs - df + 0.5) / (df + 0.5))
        else:
            idf = np.log(n_docs - df + 0.5) - np.log(df + 0.5)
            idf = np.where(idf < 0, self.eps * idf.mean(), idf)
        dl = np.asarray(tf.sum(axis=1)).ravel()
        norm = self.k1 * (1 - self.b + self.b * dl / dl.mean())
        w = tf.copy()
        rows = np.repeat(np.arange(n_docs), np.diff(w.indptr))
        w.data = w.data * (self.k1 + 1) / (w.data + norm[rows])
        self.weights = (w @ sp.diags(idf)).tocsr()
        self.idf = idf
        return self

    def query_vector(self, queries):
        # CountVectorizer counts repeated tokens, unknown tokens are dropped
        return self.vec.transform(queries).astype(np.float64)

    def score(self, queries):
        return np.asarray((self.query_vector(queries) @ self.weights.T).todense())


class TfidfCosine:
    name = "tfidf"

    def __init__(self, stopwords=True):
        self.stopwords = stopwords

    def fit(self, doc_ids, texts):
        self.doc_ids = np.asarray(doc_ids)
        self.vec = TfidfVectorizer(tokenizer=lambda t: tokenize(t, self.stopwords), lowercase=False,
                                   token_pattern=None, sublinear_tf=True)
        self.docs = self.vec.fit_transform(texts)
        return self

    def score(self, queries):
        return np.asarray((self.vec.transform(queries) @ self.docs.T).todense())
