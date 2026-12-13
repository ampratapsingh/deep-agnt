import numpy as np


def _cosine(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def answer(question, documents, model, k=3):
    chunks = []
    for doc in documents:
        text = doc["text"] if isinstance(doc, dict) else doc
        chunks.extend(chunk_document(text, 40, 10))

    if chunks:
        vectors = embed([question] + chunks)
        q_vec, chunk_vecs = vectors[0], vectors[1:]
        scored = [
            (_cosine(q_vec, vec), idx, chunk)
            for idx, (chunk, vec) in enumerate(zip(chunks, chunk_vecs))
        ]
        scored.sort(key=lambda item: (-item[0], item[1]))
        top_chunks = [chunk for _, _, chunk in scored[:k]]
    else:
        top_chunks = []

    context = "\n\n".join(top_chunks)
    prompt = f"Context:\n{context}\n\nQuestion:\n{question}\n\nAnswer:"
    return model.ask(prompt)
