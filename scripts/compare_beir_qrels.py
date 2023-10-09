"""How do BEIR's SciFact qrels relate to the original release?

Downloads BeIR/scifact-qrels (revision 2938d17, 2022-10-23) and compares
test.tsv with claims_dev.jsonl and train.tsv with claims_train.jsonl.
Result goes to results/beir_qrels_check.json.

    python scripts/compare_beir_qrels.py
"""
import csv
import json
import sys
from pathlib import Path

from huggingface_hub import hf_hub_download

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from claimret.data import load_claims  # noqa: E402

REV = "2938d17dc3b09882fdb8c12bbbe2e2dc0e75a029"


def qrels(path):
    out = {}
    with open(path) as f:
        for row in csv.DictReader(f, delimiter="\t"):
            out.setdefault(int(row["query-id"]), set()).add(int(row["corpus-id"]))
    return out


report = {"beir_revision": REV}
for beir_split, split in [("test", "dev"), ("train", "train")]:
    q = qrels(hf_hub_download("BeIR/scifact-qrels", f"{beir_split}.tsv", repo_type="dataset", revision=REV))
    claims = load_claims(split)
    ev = claims[claims["has_evidence"]]
    report[f"beir_{beir_split}_vs_scifact_{split}"] = {
        "beir_queries": len(q),
        "all_query_ids_in_split": set(q) <= set(claims.index),
        "qrels_equal_cited_doc_ids": sum(q[i] == set(claims.loc[i, "cited_doc_ids"]) for i in q),
        "qrels_equal_evidence_docs": sum(q[i] == set(claims.loc[i, "gold"]) for i in q),
        "no_evidence_claims_with_beir_qrels": int(sum(i in q for i in claims.index[~claims["has_evidence"]])),
        "evidence_claims_where_qrels_add_docs": int(sum(q[i] > set(ev.loc[i, "gold"]) for i in ev.index if i in q)),
    }
Path("results").mkdir(exist_ok=True)
Path("results/beir_qrels_check.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
