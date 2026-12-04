from collections import defaultdict

def rrf(rankings, k=60):
    scores = defaultdict(float)
    
    for ranking in rankings:
        for i, doc_id in enumerate(ranking):
            rank = i + 1
            scores[doc_id] += 1.0 / (k + rank)
            
    # Sort primarily by score (descending), break ties by doc_id (ascending)
    return sorted(scores.keys(), key=lambda doc_id: (-scores[doc_id], doc_id))

def hybrid_search(query, docs, k=3):
    bm25_ranking = bm25_rank(query, docs)
    dense_ranking = dense_rank(query, docs)
    
    # RRF fuses the rankings. In this context, it returns ranked indices
    fused_ranking = rrf([bm25_ranking, dense_ranking])
    
    # Map the fused doc_ids (indices) back to the actual documents
    try:
        return [docs[i] for i in fused_ranking[:k]]
    except TypeError:
        # Fallback if the ranking functions somehow returned the documents directly 
        # instead of their list indices.
        return fused_ranking[:k]
