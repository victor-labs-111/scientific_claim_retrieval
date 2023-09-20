import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from claimret.data import load_claims, load_corpus
from claimret.lexical import BM25
from claimret.metrics import recall_at_k, reciprocal_rank

corpus = load_corpus()
claims = load_claims("train")
claims = claims[claims.has_evidence]  # 505 of 809, the rest have nothing to find
doc_ids = corpus.doc_id.values


def evaluate(S):
    recall10, rr = [], []
    for i, (_, c) in enumerate(claims.iterrows()):
        ranked = list(doc_ids[np.argsort(-S[i])[:100]])
        recall10.append(recall_at_k(ranked, c.gold, 10))
        rr.append(reciprocal_rank(ranked, c.gold))  # 0 if not in top 100
    return np.mean(recall10), np.mean(rr)


vec = TfidfVectorizer(stop_words="english", sublinear_tf=True)
D = vec.fit_transform(corpus.text)
print("tfidf  recall@10 %.4f  RR %.4f" % evaluate((vec.transform(claims.claim) @ D.T).toarray()))

bm25 = BM25().fit(corpus.text)
print("bm25   recall@10 %.4f  RR %.4f" % evaluate(bm25.score(claims.claim)))
