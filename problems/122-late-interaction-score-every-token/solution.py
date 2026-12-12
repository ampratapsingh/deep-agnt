def maxsim(query, doc):
    q_vecs = [normalize(vec) for tok, vec in encode_query(query) if not skipped(tok)]
    d_vecs = [normalize(vec) for tok, vec in encode_doc(doc) if not skipped(tok)]

    if not q_vecs or not d_vecs:
        return 0.0

    total = 0.0
    for qv in q_vecs:
        total += max(sum(a * b for a, b in zip(qv, dv)) for dv in d_vecs)
    return total


def rank(query, docs):
    scored = [(doc_id, maxsim(query, text)) for doc_id, text in docs.items()]
    scored.sort(key=lambda item: (-item[1], item[0]))
    return scored
