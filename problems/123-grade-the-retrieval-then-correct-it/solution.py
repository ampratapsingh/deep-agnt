def decide(scores, upper=0.5, lower=-0.5):
    """Classify retrieval quality as 'correct', 'incorrect', or 'ambiguous'."""
    if not scores:
        return "incorrect"
    if any(score > upper for score in scores):
        return "correct"
    if all(score < lower for score in scores):
        return "incorrect"
    return "ambiguous"


def _refine(question, passages, grade, keep, knowledge, seen):
    """Split passages into strips, keep those scoring above keep, preserving order without duplicates."""
    for passage in passages:
        for strip in split_strips(passage):
            if grade(question, strip) > keep and strip not in seen:
                seen.add(strip)
                knowledge.append(strip)


def corrective_rag(question, docs, grade, search, upper=0.5, lower=-0.5, keep=0.0):
    """Grade retrieved docs, then keep, repair, or replace them with web search."""
    doc_scores = [grade(question, doc) for doc in docs]
    action = decide(doc_scores, upper=upper, lower=lower)

    knowledge = []
    seen = set()
    query = None

    if action in ("correct", "ambiguous"):
        _refine(question, docs, grade, keep, knowledge, seen)

    if action in ("incorrect", "ambiguous"):
        query = rewrite_query(question)
        web_passages = search(query)
        _refine(question, web_passages, grade, keep, knowledge, seen)

    return {
        "action": action,
        "query": query,
        "knowledge": knowledge,
    }
