# scifact-retrieval

Given a scientific claim, rank the 5,183 SciFact abstracts so the ones with
evidence for or against it come first. Lexical (BM25, TF-IDF) vs dense
(MiniLM, TAS-B) retrieval, and whether fusing them helps.

> This is retrieval only. Finding a relevant abstract does not mean the claim
> is true, and nothing here is medical advice. See [No-evidence claims](#claims-with-no-evidence).

## Data

Original SciFact release (Wadden et al. 2020), `data.tar.gz` from the link in
the [allenai/scifact](https://github.com/allenai/scifact) README (repo checked
at `373976c`, 2023-08-30; S3 object dated 2021-01-26, sha256 `11c62128…`,
checked in `scripts/download_data.sh`).

| split | claims | with evidence | without evidence | used for |
| --- | ---: | ---: | ---: | --- |
| train | 809 | 505 | 304 | all development and tuning |
| dev | 300 | 188 | 112 | final comparison, run once with frozen settings |
| test | 300 | - | - | unlabelled, not used |

* **Positives = annotated evidence documents** (keys of `evidence`), 1-5 per
  claim. `cited_doc_ids` is not used as relevance. Every claim cites the
  abstract it was written from, including the 38% that have no evidence in it.
* `claimret.data.check_ids()`: claim ids are unique and disjoint across splits,
  and every evidence/cited doc id exists in the corpus.
* A document is `title + ". " + abstract sentences joined`. Median 317
  word-piece tokens.

### BEIR's SciFact is a different task

BEIR's SciFact qrels (`BeIR/scifact-qrels`, revision `2938d17`) are **the
`cited_doc_ids`, not the evidence**: 300/300 BEIR test queries = SciFact dev
claims, 809/809 BEIR train = SciFact train, all with qrels equal to the cited
docs (`scripts/compare_beir_qrels.py`, `results/beir_qrels_check.json`). So in
BEIR the 112 dev claims without evidence each have a "relevant" document, and 13
evidence claims get extra relevant docs. Numbers here are not comparable to
BEIR leaderboard numbers.

## Methods

| name | what |
| --- | --- |
| `bm25` | own implementation on scipy sparse (`claimret/lexical.py`), Lucene idf, k1=0.9, b=0.3 chosen on train (`results/bm25_grid_train.csv`, the grid is flat: RR 0.79-0.82). The rank_bm25-style idf variant matches `rank_bm25` exactly (tests) |
| `tfidf` | sklearn TF-IDF (sublinear tf), cosine |
| `minilm128/256` | `sentence-transformers/all-MiniLM-L6-v2` @ `7dbbc90`, mean pooling + L2 norm, max 128/256 tokens |
| `tasb256/512` | `sentence-transformers/msmarco-distilbert-base-tas-b` @ `1d7e2b5`, CLS pooling, dot product, max 256/512 tokens |
| `rrf_*` | reciprocal rank fusion of the top-100 lists, k=60 (not tuned) |

Tokenisation for the lexical methods: lowercase, `[a-z0-9]+`, sklearn English
stop words, no stemming. Dense models are loaded with plain `transformers`
using the pooling in each checkpoint's `1_Pooling/config.json`.

**Metrics** (`claimret/metrics.py`), over claims with evidence only:
Recall@K = share of the claim's distinct evidence documents in the top K.
RR = 1/rank of the first evidence document, 0 if it isn't in the top 100.
Ties are broken by doc id.

## Results (dev, 188 claims with evidence)

`results/metrics_dev.csv`; train numbers in `results/metrics_train.csv`.

| method | R@1 | R@3 | R@10 | R@100 | RR |
| --- | ---: | ---: | ---: | ---: | ---: |
| bm25 | 0.708 | 0.828 | 0.919 | 0.959 | **0.799** |
| tfidf | 0.625 | 0.791 | 0.906 | 0.967 | 0.739 |
| minilm128 | 0.600 | 0.773 | 0.889 | 0.975 | 0.718 |
| minilm256 | 0.605 | 0.804 | 0.912 | **0.989** | 0.730 |
| tasb256 | 0.679 | 0.810 | 0.892 | 0.970 | 0.772 |
| tasb512 | 0.680 | 0.826 | 0.919 | 0.987 | 0.781 |
| rrf bm25 + minilm256 | 0.699 | 0.864 | 0.945 | **0.995** | 0.810 |
| rrf bm25 + tasb512 | 0.720 | 0.838 | 0.927 | 0.994 | 0.807 |
| rrf bm25 + minilm256 + tasb512 | **0.739** | **0.867** | **0.946** | **0.995** | **0.832** |

![recall@k](results/recall_curve_dev.png)

Paired bootstrap of the RR difference to BM25 over the same 188 claims
(`results/paired_dev.csv`, 10k resamples):

| vs bm25 | mean ΔRR | 95% CI |
| --- | ---: | --- |
| tasb512 | -0.018 | [-0.066, 0.029] |
| minilm256 | -0.068 | [-0.119, -0.019] |
| rrf bm25 + tasb512 | +0.009 | [-0.023, +0.039] |
| rrf bm25 + minilm256 + tasb512 | +0.033 | [-0.003, +0.069] |

**What this says**

* **BM25 is the strongest single retriever near the top** (best R@1 and RR).
  TAS-B at 512 tokens is close and not significantly different. MiniLM is
  clearly worse on RR.
* **Dense models find more of the evidence deeper down.** BM25 leaves 4% of
  the evidence (claim-averaged) outside its top 100 (R@100 0.959), the dense
  models about 1-3%.
  This is where fusion helps: RRF gets R@100 to 0.995 and lifts R@3/R@10 too.
* **Fusion helps, but modestly.** The 3-way fusion is the best on every metric
  on dev (+0.033 RR over BM25), but the CI just touches 0. On train
  (development data, 505 claims) all three fusions beat BM25 with CIs above 0
  (`results/paired_train.csv`). Fusing BM25 with one dense model alone is +0.01
  on dev.
* **Truncation matters for dense models.** 72% of abstracts are cut at 256
  tokens and 98% at 128, only 9% at 512. TAS-B 256→512: RR 0.772→0.781,
  R@10 0.892→0.919. MiniLM 128→256: R@100 0.975→0.989.

### Where lexical vs dense wins

`results/groups_dev.csv` / `groups_train.csv`. The claim groups are heuristics
(`claimret/evaluate.py`):

| group (dev) | claims | bm25 RR | tasb512 RR | minilm256 RR |
| --- | ---: | ---: | ---: | ---: |
| has acronym / gene-style token (CTCF, PPM1D, AMPK) | 84 | **0.833** | 0.773 | 0.732 |
| no acronym | 104 | 0.771 | **0.787** | 0.729 |
| has a rare term (≤2 docs) | 88 | **0.871** | 0.830 | 0.804 |
| no rare term | 100 | 0.735 | **0.737** | 0.666 |
| has negation | 19 | **0.835** | 0.743 | 0.728 |

* **Acronyms and rare terms favour BM25**, on train as well (acronym claims:
  0.854 vs 0.804). Exact gene/protein symbols are strong lexical anchors that
  the general-domain encoders blur (`results/examples_dev.md`: "Activation of
  PPM1D suppresses p53 function" – BM25 ranks both evidence abstracts 1-2,
  TAS-B returns generic p53 papers).
* Without such anchors, TAS-B is level with or slightly ahead of BM25.
* **Negation**: only 19 dev claims, and the direction flips between dev and
  train (train: TAS-B 0.818 vs BM25 0.791, 49 claims). No conclusion. Neither
  method can use negation anyway: BM25 drops "not" as a stop word, and the
  encoders aren't trained to separate a claim from its negation.

### Claims with no evidence

112 dev claims have no annotated evidence (`results/no_evidence_dev.json`):

* The top-1 retrieval score is a weak signal for "nothing to find": ROC AUC
  0.67-0.72 for telling evidence from no-evidence claims, depending on method.
  A score threshold would abstain on many good claims or keep many empty ones.
* For 52-59% of these claims (BM25: 58%) the abstract the claim was written
  from is still in the top 10, and BM25 ranks it first for 26 of 112. The
  retriever finds the right topic, but the annotators found no sentence there
  that supports or refutes the claim. **High retrieval recall cannot establish
  that a claim is true**, which is a job for a separate verification step
  (SciFact's rationale selection + label prediction).

## Compute

2-core CPU, no GPU. BM25/TF-IDF index + all queries: ~1 s. Corpus encoding
(`cache/*.json`): MiniLM-128 100 s, MiniLM-256 196 s (batch 8), TAS-B-256 694
s (batch 32), TAS-B-512 991 s (batch 8, in 7 worker processes). Encoding the
whole corpus in one process grew memory by ~5 MB/s and got OOM-killed on an
8 GB machine, hence `encode_corpus.py` (chunks of 800 documents, each in a
fresh process, ≤2.6 GB).

## Running

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
bash scripts/download_data.sh          # 3 MB, sha256 checked
python scripts/download_models.py      # ~360 MB
python encode_corpus.py minilm 128; python encode_corpus.py minilm 256
python encode_corpus.py tasb 256;   python encode_corpus.py tasb 512    # ~35 min total on CPU
python tune_bm25.py                    # train only
python run_retrieval.py --split train
python run_retrieval.py --split dev
python analysis.py --split dev
pytest
```

## Caveats

* Dev was used once for the final table, but it is SciFact's official dev
  set and many published systems tuned on it. There is no labelled held-out
  set beyond it.
* Only BM25's k1/b were tuned (on train). RRF k, max lengths and pooling are
  defaults or model-card settings. Truncation lengths are all reported, not
  chosen.
* No stemming, no domain-specific encoder (e.g. SPECTER, a PubMed BERT). Both
  would likely change the lexical/dense picture.
* The claim groups are regex/df heuristics and overlap. Small groups (negation)
  are noisy.
* 188 dev claims: differences under ~0.03 RR are inside the bootstrap noise.

## Layout

```
claimret/   data.py lexical.py dense.py fusion.py metrics.py evaluate.py
tune_bm25.py  encode_corpus.py  run_retrieval.py  analysis.py
scripts/    download_data.sh download_models.py compare_beir_qrels.py
notebooks/  01_data.ipynb
results/    runs/*.json (top-100 per claim), metric/group/paired tables, examples, plots
tests/
```

## References

* Wadden et al. 2020. Fact or Fiction: Verifying Scientific Claims. EMNLP.
* Thakur et al. 2021. BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models. NeurIPS Datasets & Benchmarks.
* Robertson & Zaragoza 2009. The Probabilistic Relevance Framework: BM25 and Beyond.
* Hofstätter et al. 2021. Efficiently Teaching an Effective Dense Retriever with Balanced Topic Aware Sampling (TAS-B). SIGIR.
* Wang et al. 2020. MiniLM. / Reimers & Gurevych 2019. Sentence-BERT.
* Cormack, Clarke & Buettcher 2009. Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods. SIGIR.
