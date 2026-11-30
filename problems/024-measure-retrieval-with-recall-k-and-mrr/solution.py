
def recall_at_k(retrieved, relevant, k):
    if not relevant:
        return 0.0

    top_k = retrieved[:k]

    hits = len(set(top_k) & set(relevant))

    return hits / len(relevant)


def mrr(runs):
    if not runs:
        return 0.0

    total_reciprocal_rank = 0.0

    for retrieved, relevant in runs:
        reciprocal_rank = 0.0

        for rank, doc in enumerate(retrieved, start=1):
            if doc in relevant:
                reciprocal_rank = 1.0 / rank
                break

        total_reciprocal_rank += reciprocal_rank

    return total_reciprocal_rank / len(runs)
