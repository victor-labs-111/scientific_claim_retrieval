"""Plots + example rankings from the saved runs.

    python analysis.py --split dev

results/recall_curve_<split>.png, results/examples_<split>.md,
results/paired_<split>.csv (paired bootstrap of RR differences vs BM25)
"""
import argparse
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from claimret.data import load_claims, load_corpus  # noqa: E402
from claimret.evaluate import KS  # noqa: E402

MAIN = ["bm25", "tfidf", "minilm256", "tasb512", "rrf_bm25_tasb512"]


def load_run(split, name):
    with open(f"results/runs/{split}_{name}.json") as f:
        return {int(k): v for k, v in json.load(f).items()}


def plot(split, metrics):
    fig, ax = plt.subplots(figsize=(6, 4))
    for _, r in metrics[metrics["method"].isin(MAIN)].iterrows():
        ax.plot(KS, [r[f"R@{k}"] for k in KS], marker="o", label=r["method"])
    ax.set_xscale("log")
    ax.set_xticks(KS)
    ax.set_xticklabels(KS)
    ax.set_xlabel("K")
    ax.set_ylabel("Recall@K (evidence claims)")
    ax.set_title(f"SciFact {split}")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(f"results/recall_curve_{split}.png", dpi=120)


def show(claim, run, corpus, gold, n=3):
    lines = [f"**{claim['claim']}** (claim {claim['id']}, gold: {gold or 'none'})\n"]
    for i, d in enumerate(run["docs"][:n], 1):
        mark = " ✓" if d in gold else ""
        lines.append(f"{i}. [{d}] {corpus.loc[d, 'title'][:110]}{mark}")
    return "\n".join(lines)


def examples(split):
    corpus = load_corpus()
    claims = load_claims(split)
    pc = pd.read_csv(f"results/per_claim_{split}.csv")
    rr = pc.pivot(index="claim_id", columns="method", values="RR")
    bm, de = load_run(split, "bm25"), load_run(split, "tasb512")
    out = [f"# Example rankings ({split})\n", "Top 3 titles per method, ✓ = annotated evidence.\n"]

    sections = [
        ("BM25 finds it, TAS-B doesn't (RR 1 vs < 0.1)", rr[(rr["bm25"] == 1) & (rr["tasb512"] < 0.1)].index[:3]),
        ("TAS-B finds it, BM25 doesn't (RR 1 vs < 0.1)", rr[(rr["tasb512"] == 1) & (rr["bm25"] < 0.1)].index[:3]),
        ("Both miss (RR < 0.1 for every method)", rr[(rr[MAIN] < 0.1).all(axis=1)].index[:3]),
    ]
    for title, ids in sections:
        out.append(f"## {title}\n")
        for cid in ids:
            c = claims.loc[cid]
            out.append("BM25:\n\n" + show(c, bm[cid], corpus, c["gold"]) + "\n")
            out.append("TAS-B:\n\n" + show(c, de[cid], corpus, c["gold"]) + "\n")

    out.append("## Claims with no evidence\n")
    ne = claims[~claims["has_evidence"]]
    at1 = ne[[bm[cid]["docs"][0] in c["cited_doc_ids"] for cid, c in ne.iterrows()]]
    out.append(f"BM25 ranks the abstract a no-evidence claim was written from (cited_doc_ids) first for "
               f"{len(at1)} of {len(ne)} such claims. Retrieval found the right topic, but the annotators "
               "found no sentence in it that supports or refutes the claim. Three of them:\n")
    for cid, c in at1.head(3).iterrows():
        out.append(show(c, bm[cid], corpus, c["cited_doc_ids"]).replace("gold:", "cited (not evidence):") + "\n")
    with open(f"results/examples_{split}.md", "w") as f:
        f.write("\n".join(out))


def paired(split, base="bm25", n_boot=10000, seed=0):
    """mean RR difference (method - base) over the same claims, 95% CI from a
    paired bootstrap over claims"""
    pc = pd.read_csv(f"results/per_claim_{split}.csv")
    rr = pc.pivot(index="claim_id", columns="method", values="RR")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(rr), size=(n_boot, len(rr)))
    rows = []
    for m in rr.columns:
        if m == base:
            continue
        d = (rr[m] - rr[base]).values
        boots = d[idx].mean(axis=1)
        rows.append({"method": m, "vs": base, "mean_diff_RR": d.mean(), "ci_low": np.percentile(boots, 2.5),
                     "ci_high": np.percentile(boots, 97.5), "claims": len(d),
                     "better": int((d > 0).sum()), "worse": int((d < 0).sum()), "tied": int((d == 0).sum())})
    pd.DataFrame(rows).to_csv(f"results/paired_{split}.csv", index=False, float_format="%.4f")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=["train", "dev"], default="dev")
    a = p.parse_args()
    plot(a.split, pd.read_csv(f"results/metrics_{a.split}.csv"))
    examples(a.split)
    paired(a.split)
