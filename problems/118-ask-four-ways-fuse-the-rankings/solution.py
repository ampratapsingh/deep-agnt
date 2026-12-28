import re


_LIST_MARKER = re.compile(r"^(?:[-*•]|\d+[.)])\s+")


def _normalize_key(text):
    return " ".join(text.split()).lower()


def parse_queries(reply):
    """Parse one query per line from a model reply, stripping list markers and headers."""
    if not reply:
        return []

    queries = []
    for raw_line in reply.splitlines():
        line = raw_line.strip()
        line = _LIST_MARKER.sub("", line).strip()
        line = line.strip("\"'")
        line = " ".join(line.split())
        if not line or line.endswith(":"):
            continue
        queries.append(line)
    return queries


def fusion_search(question, generate, search, n=4, top=5, depth=10):
    """Generate query rewrites, search each, and fuse rankings with RRF."""
    prompt = QUERIES_PROMPT.format(n=n, question=question)
    reply = generate(prompt)

    queries = [question]
    seen = {_normalize_key(question)}

    for rewrite in parse_queries(reply):
        if len(queries) - 1 >= n:
            break
        key = _normalize_key(rewrite)
        if key not in seen:
            seen.add(key)
            queries.append(rewrite)

    scores = {}
    for query in queries:
        hits = search(query, depth)
        for rank, hit in enumerate(hits, start=1):
            doc_id = hit["id"]
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (RRF_K + rank)

    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:top]
    return {"queries": queries, "results": ranked}
