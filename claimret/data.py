import json

import pandas as pd

DATA_DIR = "data/scifact"


def _jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def load_corpus():
    df = pd.DataFrame(_jsonl(f"{DATA_DIR}/corpus.jsonl"))
    df["text"] = df["title"] + ". " + df["abstract"].map(" ".join)
    return df.set_index("doc_id", drop=False)


def load_claims(split):
    df = pd.DataFrame(_jsonl(f"{DATA_DIR}/claims_{split}.jsonl"))
    # relevant docs = docs with annotated evidence (keys of `evidence`).
    # NOT cited_doc_ids: claims with no evidence still cite the abstract they
    # were written from, so using cited_doc_ids counts those as "found"
    df["gold"] = df["evidence"].map(lambda e: sorted(int(k) for k in e) if e else [])
    df["has_evidence"] = df["gold"].map(len) > 0
    return df.set_index("id", drop=False)
