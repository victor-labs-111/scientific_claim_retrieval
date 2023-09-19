import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from claimret.data import load_claims, load_corpus
from claimret.lexical import BM25

corpus = load_corpus()
claims = load_claims("train")
claims = claims[claims.has_evidence]  # 505 of 809, the rest have nothing to find
doc_ids = corpus.doc_id.values


def evaluate(S):
    recall10, rr = [], []
    for i, (_, c) in enumerate(claims.iterrows()):
        ranked = doc_ids[np.argsort(-S[i])]
        gold = set(c.gold)
        recall10.append(len(gold & set(ranked[:10])) / len(gold))
        first = [r for r, d in enumerate(ranked, 1) if d in gold][0]
        rr.append(1 / first)
    return np.mean(recall10), np.mean(rr)


vec = TfidfVectorizer(stop_words="english", sublinear_tf=True)
D = vec.fit_transform(corpus.text)
print("tfidf  recall@10 %.4f  mrr %.4f" % evaluate((vec.transform(claims.claim) @ D.T).toarray()))

bm25 = BM25().fit(corpus.text)
print("bm25   recall@10 %.4f  mrr %.4f" % evaluate(bm25.score(claims.claim)))
