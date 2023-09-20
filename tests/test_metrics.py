import pytest

from claimret.metrics import recall_at_k, reciprocal_rank


def test_spec_example():
    # two gold documents retrieved at ranks 2 and 5
    ranked = ["a", "g1", "b", "c", "g2", "d"]
    gold = {"g1", "g2"}
    assert recall_at_k(ranked, gold, 3) == pytest.approx(0.5)
    assert recall_at_k(ranked, gold, 5) == pytest.approx(1.0)
    assert reciprocal_rank(ranked, gold) == pytest.approx(0.5)


def test_miss_is_zero():
    assert reciprocal_rank(["a", "b"], {"z"}) == 0.0
    assert recall_at_k(["a", "b"], {"z"}, 2) == 0.0


def test_rr_truncation():
    ranked = [f"d{i}" for i in range(150)]
    assert reciprocal_rank(ranked, {"d120"}) == 0.0  # beyond rank 100
    assert reciprocal_rank(ranked, {"d99"}) == pytest.approx(1 / 100)
    assert reciprocal_rank(ranked, {"d120"}, max_rank=200) == pytest.approx(1 / 121)


def test_distinct_documents():
    # duplicates in the gold list don't count twice
    assert recall_at_k(["a"], ["a", "a", "b"], 1) == pytest.approx(0.5)


def test_no_evidence_raises():
    with pytest.raises(ValueError):
        recall_at_k(["a"], [], 1)
    with pytest.raises(ValueError):
        reciprocal_rank(["a"], set())
