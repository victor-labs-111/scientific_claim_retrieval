"""Rank the SciFact corpus for every claim of a split with every method,
save the top-100 runs and the metric tables.

    python run_retrieval.py --split train     # development
    python run_retrieval.py --split dev       # final comparison, run once

Run encode_corpus.py for the four dense settings first (one process each),
otherwise the corpus gets encoded here and tas-b 512 may run out of memory.

Writes results/runs/<split>_<method>.json, results/metrics_<split>.csv,
results/per_claim_<split>.csv, results/groups_<split>.csv,
results/no_evidence_<split>.json
"""
import argparse
import gc
import json
import time
from pathlib import Path

import pandas as pd

from claimret.data import load_claims, load_corpus
from claimret.dense import DenseRetriever
from claimret.evaluate import by_group, claim_groups, no_evidence_report, per_claim, rank, summarise
from claimret.fusion import rrf
from claimret.lexical import BM25, TfidfCosine

# chosen on train (tune_bm25.py, results/bm25_grid_train.csv), frozen 2023-09-24
BM25_PARAMS = {"k1": 0.9, "b": 0.3}
DENSE = [("minilm", 128), ("minilm", 256), ("tasb", 256), ("tasb", 512)]
DENSE_BATCH = 8  # tas-b at 512 tokens with batch 32 + all models loaded at once got OOM-killed (8 GB)
FUSIONS = {
    "rrf_bm25_minilm256": ["bm25", "minilm256"],
    "rrf_bm25_tasb512": ["bm25", "tasb512"],
    "rrf_bm25_minilm256_tasb512": ["bm25", "minilm256", "tasb512"],
}
OUT = Path("results")


def save_run(split, name, run):
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    payload = {str(cid): {"docs": docs, "scores": [round(s, 6) for s in scores]} for cid, (docs, scores) in run.items()}
    (OUT / "runs" / f"{split}_{name}.json").write_text(json.dumps(payload))


def main(split):
    corpus = load_corpus()
    claims = load_claims(split)
    if not claims["has_evidence"].any():
        raise SystemExit(f"{split} has no evidence labels, nothing to evaluate")

    bm25 = BM25(**BM25_PARAMS)
    runs, info = {}, {}
    # dense models are loaded one at a time and dropped after ranking
    for spec in [bm25, TfidfCosine()] + DENSE:
        r = DenseRetriever(*spec, batch_size=DENSE_BATCH) if isinstance(spec, tuple) else spec
        t = time.time()
        r.fit(corpus.index, corpus["text"])
        fit_s = time.time() - t
        t = time.time()
        runs[r.name] = rank(r, claims)
        enc = getattr(r, "encode_seconds", fit_s)  # dense: corpus encoding time, even when cached
        info[r.name] = {"fit_seconds": round(enc, 1) if enc is not None else None,
                        "query_seconds": round(time.time() - t, 1)}
        if hasattr(r, "truncation_share"):
            info[r.name]["docs_truncated"], info[r.name]["median_doc_tokens"] = r.truncation_share(list(corpus["text"]))
        print(f"{r.name:12s} done ({info[r.name]})", flush=True)
        if isinstance(spec, tuple):
            del r
            gc.collect()

    for name, parts in FUSIONS.items():
        runs[name] = {cid: rrf([runs[p][cid][0] for p in parts]) for cid in claims.index}

    pcs, rows = {}, []
    for name, run in runs.items():
        save_run(split, name, run)
        pcs[name] = per_claim(run, claims)
        rows.append({"method": name, **summarise(pcs[name]), **info.get(name, {})})
    metrics = pd.DataFrame(rows)
    metrics.to_csv(OUT / f"metrics_{split}.csv", index=False, float_format="%.4f")
    pd.concat([pc.assign(method=m) for m, pc in pcs.items()]).to_csv(OUT / f"per_claim_{split}.csv", index=False,
                                                                       float_format="%.4f")

    groups = claim_groups(claims, bm25)
    keep = {m: pcs[m] for m in ["bm25", "minilm256", "tasb512", "rrf_bm25_tasb512"]}
    by_group(keep, groups).to_csv(OUT / f"groups_{split}.csv", index=False, float_format="%.4f")
    groups.to_csv(OUT / f"claim_groups_{split}.csv")

    ne = {m: no_evidence_report(runs[m], claims) for m in ["bm25", "minilm256", "tasb512", "rrf_bm25_tasb512"]}
    (OUT / f"no_evidence_{split}.json").write_text(json.dumps(ne, indent=2))
    print(metrics[["method", "claims", "R@1", "R@3", "R@10", "R@100", "RR"]].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--split", choices=["train", "dev"], required=True)
    main(p.parse_args().split)
