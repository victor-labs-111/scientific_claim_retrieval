"""lexical + dense on train (development) or dev (final, once)

    python baseline.py train
"""
import sys

from claimret.data import load_claims, load_corpus
from claimret.evaluate import per_claim, rank, summarise
from claimret.dense import DenseRetriever
from claimret.lexical import BM25, TfidfCosine

# picked on train with tune_bm25.py, frozen now
BM25_PARAMS = {"k1": 0.9, "b": 0.3}

split = sys.argv[1] if len(sys.argv) > 1 else "train"
corpus = load_corpus()
claims = load_claims(split)

dense = [DenseRetriever(m, n) for m, n in [("minilm", 128), ("minilm", 256), ("tasb", 256), ("tasb", 512)]]
for r in [TfidfCosine(), BM25(**BM25_PARAMS)] + dense:
    r.fit(corpus.index, corpus["text"])
    if hasattr(r, "truncation_share"):
        print(r.name, "docs truncated, median tokens:", r.truncation_share(list(corpus["text"])))
    s = summarise(per_claim(rank(r, claims), claims))
    print(f"{r.name:6s} {getattr(r, 'k1', '')} {getattr(r, 'b', '')}  R@10 {s['R@10']:.4f}  RR {s['RR']:.4f}  ({s['claims']} claims)")
