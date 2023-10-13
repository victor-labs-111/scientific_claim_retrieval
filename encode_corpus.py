"""Encode the corpus for one dense model and store it in cache/ (the same files
DenseRetriever.fit would write).

    python encode_corpus.py minilm 128
    python encode_corpus.py minilm 256
    python encode_corpus.py tasb 256
    python encode_corpus.py tasb 512

Memory: on CPU the process keeps growing while it encodes (~5 MB/s for tas-b
at 512 tokens; torch/malloc doesn't give memory back with so many different
batch shapes), and a full pass got OOM-killed on an 8 GB machine. So the
corpus is split into chunks (sorted by length) and every chunk is encoded in
a fresh worker process that exits afterwards.
"""
import argparse
import json
import multiprocessing as mp
import resource
import time

import numpy as np

from claimret.data import load_corpus
from claimret.dense import CACHE, DenseRetriever


def _encode_chunk(args):
    model, max_len, batch_size, texts = args
    r = DenseRetriever(model, max_len, batch_size=batch_size)
    emb = r.encode(texts)
    return emb, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model", choices=["minilm", "tasb"])
    p.add_argument("max_len", type=int)
    p.add_argument("--batch-size", type=int, default=8)
    p.add_argument("--chunk", type=int, default=800, help="documents per worker process")
    a = p.parse_args()

    corpus = load_corpus()
    texts = list(corpus["text"])
    order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    chunks = [order[i : i + a.chunk] for i in range(0, len(order), a.chunk)]

    t = time.time()
    out = np.zeros((len(texts), 384 if a.model == "minilm" else 768), dtype=np.float32)
    peaks = []
    ctx = mp.get_context("spawn")
    with ctx.Pool(1, maxtasksperchild=1) as pool:
        jobs = [(a.model, a.max_len, a.batch_size, [texts[i] for i in c]) for c in chunks]
        for c, (emb, peak) in zip(chunks, pool.imap(_encode_chunk, jobs)):
            out[c] = emb
            peaks.append(peak)
            print(f"  chunk {len(peaks)}/{len(chunks)} peak RSS {peak} MB", flush=True)
    seconds = round(time.time() - t, 1)

    name = f"{a.model}{a.max_len}"
    CACHE.mkdir(exist_ok=True)
    np.save(CACHE / f"{name}.npy", out)
    (CACHE / f"{name}.ids").write_text("\n".join(str(d) for d in corpus.index))
    (CACHE / f"{name}.json").write_text(json.dumps({"encode_seconds": seconds, "batch_size": a.batch_size,
                                                    "chunk": a.chunk, "max_worker_rss_mb": max(peaks)}))
    print(f"{name}: {out.shape}, {seconds}s, max worker RSS {max(peaks)} MB")
