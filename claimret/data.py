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
    # relevant docs: use cited_doc_ids like BEIR does
    # TODO evidence vs cited_doc_ids? see notebook
    df["gold"] = df["cited_doc_ids"]
    return df.set_index("id", drop=False)
