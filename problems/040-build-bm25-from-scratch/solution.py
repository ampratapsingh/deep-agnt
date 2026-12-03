
import math
import re
from collections import Counter

def tokenize(text):
    return re.findall(r'[a-z0-9]+', text.lower())


def bm25_scores(query, docs, k1=1.5, b=0.75):
    N = len(docs)

    if N == 0:
        return []

    tokenized_docs = [tokenize(doc) for doc in docs]
    query_tokens = tokenize(query)

    doc_lengths = [len(doc) for doc in tokenized_docs]
    avgdl = sum(doc_lengths) / N

    doc_freqs = [Counter(doc) for doc in tokenized_docs]

    df = Counter()
    for doc in tokenized_docs:
        df.update(set(doc))

    scores = []

    for i, doc in enumerate(tokenized_docs):
        score = 0.0

        for term in query_tokens:
            tf = doc_freqs[i][term]
            n = df[term]

            idf = math.log(
                (N - n + 0.5) / (n + 0.5) + 1
            )

            if avgdl == 0:
                continue

            denominator = tf + k1 * (
                1 - b + b * doc_lengths[i] / avgdl
            )

            score += idf * tf * (k1 + 1) / denominator

        scores.append(score)

    return scores


def bm25_top(query, docs, k=3):
    scores = bm25_scores(query, docs)

    indices = [
        i for i in range(len(docs))
        if scores[i] > 0
    ]

    indices.sort(
        key=lambda i: scores[i],
        reverse=True
    )

    return [docs[i] for i in indices[:k]]
