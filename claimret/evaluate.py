"""Ranking claims, per-claim metrics, claim groups and the no-evidence check."""
import re

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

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


# --- claim groups for failure analysis -------------------------------------

ACRONYM = re.compile(r"\b(?=[A-Za-z0-9-]*[A-Z][A-Za-z0-9-]*[A-Z])[A-Za-z0-9-]{2,}\b")
NEGATION = re.compile(r"\b(not|no|never|without|cannot|lack|lacks|fail|fails|unable|neither|nor|absence)\b|n't\b",
                      re.I)


def claim_groups(claims, bm25, rare_df=2):
    """boolean columns: acronym / negation / rare_term (a claim token that
    appears in <= rare_df corpus documents, including 0)"""
    vocab = bm25.vec.vocabulary_
    df = np.diff(bm25.weights.tocsc().indptr)
    analyzer = bm25.vec.build_analyzer()

    def rare(text):
        return any(t not in vocab or df[vocab[t]] <= rare_df for t in analyzer(text))

    g = pd.DataFrame(index=claims.index)
    g["acronym"] = claims["claim"].map(lambda t: bool(ACRONYM.search(t)))
    g["negation"] = claims["claim"].map(lambda t: bool(NEGATION.search(t)))
    g["rare_term"] = claims["claim"].map(rare)
    return g


def by_group(pcs, groups):
    """pcs: dict method -> per-claim frame. Mean RR and R@10 per group."""
    rows = []
    for col in groups.columns:
        for flag in (True, False):
            ids = set(groups.index[groups[col] == flag])
            row = {"group": col, "value": flag}
            for m, pc in pcs.items():
                sub = pc[pc["claim_id"].isin(ids)]
                row["claims"] = len(sub)
                row[f"{m}_RR"] = sub["RR"].mean()
                row[f"{m}_R@10"] = sub["R@10"].mean()
            rows.append(row)
    return pd.DataFrame(rows)


def no_evidence_report(run, claims, k=10):
    """Claims without evidence can't be scored with recall/RR. Two checks:
    * does the top-1 score separate evidence from no-evidence claims? (ROC AUC)
    * how often does the abstract the claim was written from (cited_doc_ids)
      come back in the top k anyway? -- retrieval finding the topic is not the
      same as the abstract supporting or refuting the claim
    """
    lab = claims[claims["evidence"].notna() | claims["has_evidence"]]
    top1 = np.array([run[int(c)][1][0] for c in lab.index])
    has = lab["has_evidence"].values
    ne = lab[~lab["has_evidence"]]
    cited_hit = [bool(set(c["cited_doc_ids"]) & set(run[int(cid)][0][:k])) for cid, c in ne.iterrows()]
    return {
        "claims_with_evidence": int(has.sum()),
        "claims_without_evidence": int((~has).sum()),
        "top1_score_auc_evidence_vs_none": float(roc_auc_score(has, top1)) if 0 < has.sum() < len(has) else None,
        "mean_top1_with_evidence": float(top1[has].mean()),
        "mean_top1_without_evidence": float(top1[~has].mean()),
        f"no_evidence_claims_with_cited_doc_in_top{k}": float(np.mean(cited_hit)) if cited_hit else None,
    }
