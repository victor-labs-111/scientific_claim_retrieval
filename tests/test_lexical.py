import numpy as np
import pytest
from rank_bm25 import BM25Okapi

from claimret.fusion import rrf
from claimret.lexical import BM25, TfidfCosine, tokenize

DOCS = [
    "Vitamin D deficiency is linked to bone loss in elderly women.",
    "Statins reduce LDL cholesterol and cardiovascular events.",
    "Vitamin C does not prevent the common cold in most adults.",
    "Bone density increases with resistance training.",
    "The common cold is caused by many different viruses.",
]
QUERIES = ["vitamin d bone", "cold vitamin vitamin", "statins cholesterol", "unknownword"]


def test_tokenize():
    assert tokenize("IL-6 levels, not TNF!") == ["il", "6", "levels", "tnf"]
    assert tokenize("IL-6 levels, not TNF!", stopwords=False) == ["il", "6", "levels", "not", "tnf"]


@pytest.mark.parametrize("k1,b", [(1.5, 0.75), (0.9, 0.4), (1.2, 0.0)])
def test_okapi_matches_rank_bm25(k1, b):
    ours = BM25(k1=k1, b=b, idf="okapi").fit(range(len(DOCS)), DOCS)
    ref = BM25Okapi([tokenize(d) for d in DOCS], k1=k1, b=b, epsilon=0.25)
    for q in QUERIES:
        np.testing.assert_allclose(ours.score([q])[0], ref.get_scores(tokenize(q)), rtol=1e-9, atol=1e-12)


def test_lucene_idf_positive():
    # a term in every document would get negative idf with the plain okapi formula
    docs = ["cell cell growth", "cell death", "cell signal"]
    bm = BM25(idf="lucene").fit(range(3), docs)
    assert (bm.idf > 0).all()
    assert bm.score(["cell"])[0].min() > 0


def test_bad_idf():
    with pytest.raises(ValueError):
        BM25(idf="robertson")


def test_tfidf_ranks_exact_match_first():
    t = TfidfCosine().fit(range(len(DOCS)), DOCS)
    assert int(np.argmax(t.score(["statins LDL cholesterol"])[0])) == 1


def test_rrf_toy():
    # d1 is 1st and 2nd -> 1/61 + 1/62 beats d2 (2nd, 1st -> same) on id tie-break
    docs, scores = rrf([["d1", "d2", "d3"], ["d2", "d1"]], k=60)
    assert docs[:2] == ["d1", "d2"]
    assert scores[0] == pytest.approx(1 / 61 + 1 / 62)
    assert docs[2] == "d3" and scores[2] == pytest.approx(1 / 63)


def test_rrf_top():
    docs, _ = rrf([list(range(10))], top=3)
    assert docs == [0, 1, 2]
