
import numpy as np

def cosine_similarity(query, documents):
    dot_products = np.dot(documents, query)

    query_norm = np.linalg.norm(query)
    document_norms = np.linalg.norm(documents, axis=1)

    denominator = query_norm * document_norms

    similarities = np.divide(
        dot_products,
        denominator,
        out=np.zeros_like(dot_products, dtype=float),
        where=denominator != 0
    )

    return similarities
