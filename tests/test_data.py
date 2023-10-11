import json

import numpy as np
import pytest

from claimret.data import check_ids, load_claims, load_corpus
from claimret.evaluate import claim_groups, no_evidence_report, per_claim
from claimret.lexical import BM25


def write(path, rows):
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


@pytest.fixture
def data(tmp_path):
    write(tmp_path / "corpus.jsonl", [
        {"doc_id": 10, "title": "Aspirin and stroke", "abstract": ["Aspirin lowers stroke risk."], "structured": False},
        {"doc_id": 20, "title": "TNF in arthritis", "abstract": ["TNF drives inflammation."], "structured": False},
        {"doc_id": 30, "title": "Sleep", "abstract": ["Sleep is important."], "structured": False},
    ])
    write(tmp_path / "claims_train.jsonl", [
        {"id": 1, "claim": "Aspirin reduces stroke risk.", "evidence": {"10": []}, "cited_doc_ids": [10]},
        {"id": 2, "claim": "TNF does not cause inflammation.", "evidence": {}, "cited_doc_ids": [20]},
    ])
    write(tmp_path / "claims_dev.jsonl", [
        {"id": 3, "claim": "Sleep matters.", "evidence": {"30": [], "10": []}, "cited_doc_ids": [30]},
    ])
    write(tmp_path / "claims_test.jsonl", [{"id": 4, "claim": "Something."}])
    return tmp_path


def test_check_ids(data):
    r = check_ids(data)
    assert r["train_with_evidence"] == 1 and r["train_no_evidence"] == 1
    assert r["test_claims"] == 1


def test_shared_claim_id_raises(data):
    write(data / "claims_test.jsonl", [{"id": 1, "claim": "dup"}])
    with pytest.raises(ValueError, match="shared"):
        check_ids(data)


def test_unknown_evidence_doc_raises(data):
    write(data / "claims_dev.jsonl", [{"id": 3, "claim": "x", "evidence": {"999": []}, "cited_doc_ids": [999]}])
    with pytest.raises(ValueError, match="not in corpus"):
        check_ids(data)


def test_gold_is_evidence_not_cited(data):
    c = load_claims("train", data)
    assert c.loc[1, "gold"] == [10]
    assert c.loc[2, "gold"] == [] and not c.loc[2, "has_evidence"]
    assert load_claims("dev", data).loc[3, "gold"] == [10, 30]
    assert not load_claims("test", data)["has_evidence"].any()


def test_no_evidence_claims_not_scored(data):
    c = load_claims("train", data)
    run = {1: ([10, 20, 30], [3.0, 1.0, 0.5]), 2: ([20, 10, 30], [2.0, 1.0, 0.1])}
    pc = per_claim(run, c)
    assert list(pc["claim_id"]) == [1]
    rep = no_evidence_report(run, c, k=1)
    assert rep["claims_without_evidence"] == 1
    assert rep["no_evidence_claims_with_cited_doc_in_top1"] == 1.0  # cited doc found, still no evidence


def test_groups(data):
    corpus = load_corpus(data)
    bm = BM25().fit(corpus.index, corpus["text"])
    g = claim_groups(load_claims("train", data), bm)
    assert g.loc[2, "acronym"] and g.loc[2, "negation"]
    assert not g.loc[1, "acronym"] and not g.loc[1, "negation"]
    assert np.all(g["rare_term"])  # 3-document corpus: every term is rare
