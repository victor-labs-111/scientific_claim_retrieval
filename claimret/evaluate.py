"""Ranking claims and per-claim metrics."""
import numpy as np
import pandas as pd

from .metrics import MAX_RANK, recall_at_k, reciprocal_rank

KS = [1, 3, 5, 10, 20, 100]


def rank(retriever, claims, top=MAX_RANK, batch=256):
    """claim id -> (doc ids best first, scores). Ties broken by doc id."""
    out = {}
    ids, texts = list(claims.index), list(claims["claim"])
    doc_ids = retriever.doc_ids
    for s in range(0, len(ids), batch):
        scores = retriever.score(texts[s : s + batch])
        for cid, row in zip(ids[s : s + batch], scores):
            order = np.lexsort((doc_ids, -row))[:top]
            out[int(cid)] = ([int(d) for d in doc_ids[order]], [float(x) for x in row[order]])
    return out


def per_claim(run, claims):
    """metrics for claims with evidence only"""
    rows = []
    for cid, c in claims[claims["has_evidence"]].iterrows():
        ranked = run[int(cid)][0]
        row = {"claim_id": int(cid), "n_gold": len(c["gold"])}
        for k in KS:
            row[f"R@{k}"] = recall_at_k(ranked, c["gold"], k)
        row["RR"] = reciprocal_rank(ranked, c["gold"])
        rows.append(row)
    return pd.DataFrame(rows)


def summarise(pc):
    cols = [f"R@{k}" for k in KS] + ["RR"]
    out = pc[cols].mean().to_dict()
    out["claims"] = len(pc)
    return out
