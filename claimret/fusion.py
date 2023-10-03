"""Reciprocal rank fusion (Cormack, Clarke & Buettcher 2009).

score(d) = sum over input rankings r of 1 / (k + rank_r(d)),  rank starting at 1.
Documents missing from a ranking contribute nothing for it. k = 60 as in the
paper, not tuned. Ties broken by doc id so results are deterministic.
"""


def rrf(rankings, k=60, top=100):
    scores = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, 1):
            scores[doc] = scores.get(doc, 0.0) + 1.0 / (k + rank)
    ordered = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [d for d, _ in ordered[:top]], [s for _, s in ordered[:top]]
