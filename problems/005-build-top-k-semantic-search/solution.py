
def top_k_search(query, documents, k):
    if k <= 0:
        return []

    scores = cosine_similarity(query, documents)

    sorted_indices = sorted(
        range(len(scores)),
        key=lambda i: (-scores[i], i)
    )

    return [
        (i, float(scores[i]))
        for i in sorted_indices[:k]
    ]
