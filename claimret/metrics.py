"""Per-claim retrieval metrics. `ranked` = doc ids best first, `gold` = set of
annotated evidence doc ids (must be non-empty: claims without evidence are
handled separately, see evaluate.no_evidence_report).

Recall@K  = |gold ∩ top K| / |gold|          (distinct documents)
RR        = 1 / rank of the first gold doc, 0 if none in the top `max_rank`
            (we keep the top 100 per claim, so RR is truncated at 100)
"""

MAX_RANK = 100


def _check(gold):
    if not gold:
        raise ValueError("metric undefined for a claim without evidence documents")


def recall_at_k(ranked, gold, k):
    _check(gold)
    return len(set(ranked[:k]) & set(gold)) / len(set(gold))


def reciprocal_rank(ranked, gold, max_rank=MAX_RANK):
    _check(gold)
    gold = set(gold)
    for i, d in enumerate(ranked[:max_rank], 1):
        if d in gold:
            return 1.0 / i
    return 0.0
