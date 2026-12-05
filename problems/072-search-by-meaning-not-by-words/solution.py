def build_index(docs):
    texts = [doc["text"] for doc in docs]
    vectors = embedder.embed(texts)
    
    return [{"id": doc["id"], "vector": vec} for doc, vec in zip(docs, vectors)]

def search(index, query, k=3):
    query_vector = embedder.embed(query)
    
    results = []
    for item in index:
        score = cosine(query_vector, item["vector"])
        results.append((score, item["id"]))
        
    results.sort(key=lambda x: (-x[0], x[1]))
    
    return [doc_id for _, doc_id in results[:k]]
