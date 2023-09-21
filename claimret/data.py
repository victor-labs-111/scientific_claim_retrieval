"""SciFact loading (original release, data.tar.gz from the allenai/scifact README).

corpus.jsonl : doc_id, title, abstract (list of sentences), structured
claims_*.jsonl : id, claim, evidence {doc_id: [...rationales]}, cited_doc_ids
                 (claims_test.jsonl has no labels)

Positives for retrieval = the documents that appear as keys in `evidence`.
cited_doc_ids is NOT used as relevance: for claims with no evidence it still
lists the abstract the claim was written from (see README, BEIR note).
"""
import json
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/scifact")
SPLITS = ["train", "dev", "test"]


def _jsonl(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found, run scripts/download_data.sh")
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def load_corpus(data_dir=DATA_DIR):
    rows = _jsonl(Path(data_dir) / "corpus.jsonl")
    df = pd.DataFrame(rows)
    df["doc_id"] = df["doc_id"].astype(int)
    df["text"] = df["title"].str.strip() + ". " + df["abstract"].map(lambda s: " ".join(x.strip() for x in s))
    if df["doc_id"].duplicated().any():
        raise ValueError("duplicate doc_id in corpus")
    return df.set_index("doc_id", drop=False)


def load_claims(split, data_dir=DATA_DIR):
    if split not in SPLITS:
        raise ValueError(f"split must be one of {SPLITS}")
    rows = _jsonl(Path(data_dir) / f"claims_{split}.jsonl")
    df = pd.DataFrame(rows)
    if "evidence" not in df:
        df["evidence"] = None  # test split is unlabelled
    df["gold"] = df["evidence"].map(lambda e: sorted(int(k) for k in e) if e else [])
    df["has_evidence"] = df["gold"].map(len) > 0
    if df["id"].duplicated().any():
        raise ValueError(f"duplicate claim id in {split}")
    return df.set_index("id", drop=False)


def check_ids(data_dir=DATA_DIR):
    """claim ids unique and disjoint across splits, every evidence/cited doc in
    the corpus. Returns a dict of counts (raises on hard problems)."""
    corpus_ids = set(load_corpus(data_dir).index)
    seen = {}
    report = {"corpus_docs": len(corpus_ids)}
    for split in SPLITS:
        c = load_claims(split, data_dir)
        for other, ids in seen.items():
            overlap = set(c.index) & ids
            if overlap:
                raise ValueError(f"claim ids shared by {split} and {other}: {sorted(overlap)[:5]}")
        seen[split] = set(c.index)
        missing = {d for g in c["gold"] for d in g} - corpus_ids
        if missing:
            raise ValueError(f"{split}: evidence docs not in corpus: {sorted(missing)[:5]}")
        report[f"{split}_claims"] = len(c)
        if split != "test":
            cited_missing = {d for g in c["cited_doc_ids"] for d in g} - corpus_ids
            report[f"{split}_with_evidence"] = int(c["has_evidence"].sum())
            report[f"{split}_no_evidence"] = int((~c["has_evidence"]).sum())
            report[f"{split}_cited_docs_missing"] = len(cited_missing)
    return report
