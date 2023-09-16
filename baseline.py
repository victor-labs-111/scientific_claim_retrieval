import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from claimret.data import load_claims, load_corpus

corpus = load_corpus()
claims = load_claims("train")

vec = TfidfVectorizer(stop_words="english", sublinear_tf=True)
D = vec.fit_transform(corpus.text)
Q = vec.transform(claims.claim)
S = (Q @ D.T).toarray()

doc_ids = corpus.doc_id.values
recall10, rr = [], []
for i, (_, c) in enumerate(claims.iterrows()):
    ranked = doc_ids[np.argsort(-S[i])]
    gold = set(c.gold)
    recall10.append(len(gold & set(ranked[:10])) / len(gold))
    first = [r for r, d in enumerate(ranked, 1) if d in gold][0]
    rr.append(1 / first)

print("claims", len(claims))
print("recall@10", np.mean(recall10))
print("mrr", np.mean(rr))
