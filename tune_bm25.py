"""Grid search for BM25 k1 / b on the TRAIN claims only (dev is kept for the
final comparison). Writes results/bm25_grid_train.csv.

    python tune_bm25.py
"""
from pathlib import Path

import pandas as pd

from claimret.data import load_claims, load_corpus
from claimret.evaluate import per_claim, rank, summarise
from claimret.lexical import BM25

K1 = [0.6, 0.9, 1.2, 1.5, 2.0]
B = [0.3, 0.4, 0.5, 0.75, 0.9]

if __name__ == "__main__":
    corpus = load_corpus()
    train = load_claims("train")
    rows = []
    for k1 in K1:
        for b in B:
            bm = BM25(k1=k1, b=b).fit(corpus.index, corpus["text"])
            s = summarise(per_claim(rank(bm, train), train))
            rows.append({"k1": k1, "b": b, **s})
            print(f"k1={k1} b={b}  RR={s['RR']:.4f} R@10={s['R@10']:.4f}")
    df = pd.DataFrame(rows).sort_values("RR", ascending=False)
    Path("results").mkdir(exist_ok=True)
    df.to_csv("results/bm25_grid_train.csv", index=False, float_format="%.4f")
    print("best by RR:", df.iloc[0][["k1", "b", "RR", "R@10"]].to_dict())
