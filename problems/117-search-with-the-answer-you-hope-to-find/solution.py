def hyde_vector(question, write, n=4):
    prompt = HYDE_PROMPT.format(question=question)
    kept = []

    for _ in range(n):
        try:
            reply = write(prompt)
            stripped = reply.strip()
        except Exception:
            continue
        if stripped:
            kept.append(stripped)

    vectors = [embed(question)] + [embed(doc) for doc in kept]
    count = len(vectors)
    vector = [sum(vals) / count for vals in zip(*vectors)]

    return vector, kept


def hyde_search(question, passages, write, k=3, n=4):
    vector, _ = hyde_vector(question, write, n=n)
    ids = rank(vector, passages, k)

    by_id = {p["id"]: p["text"] for p in passages}
    context = "\n\n".join(f"[{pid}] {by_id[pid]}" for pid in ids)

    return {"ids": ids, "context": context}
