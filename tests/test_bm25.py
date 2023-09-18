import numpy as np
from rank_bm25 import BM25Okapi

from claimret.lexical import BM25, tokenize

DOCS = [
    "Vitamin D deficiency is linked to bone loss in elderly women.",
    "Statins reduce LDL cholesterol and cardiovascular events.",
    "Vitamin C does not prevent the common cold in most adults.",
    "Bone density increases with resistance training.",
    "The common cold is caused by many different viruses.",
]


def test_same_as_rank_bm25():
    ours = BM25(k1=1.5, b=0.75, idf="okapi").fit(DOCS)
    ref = BM25Okapi([tokenize(d) for d in DOCS], k1=1.5, b=0.75, epsilon=0.25)
    for q in ["vitamin d bone", "cold vitamin vitamin", "statins cholesterol"]:
        np.testing.assert_allclose(ours.score([q])[0], ref.get_scores(tokenize(q)))
