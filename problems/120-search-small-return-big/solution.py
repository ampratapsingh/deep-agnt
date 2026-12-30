def make_children(docs):
    """Return one child dict per sentence in document order."""
    children = []
    for doc in docs:
        doc_id = doc["id"]
        pos = 0
        for sec_idx, section in enumerate(doc["sections"]):
            for sentence in section["sentences"]:
                children.append(
                    {
                        "text": sentence,
                        "doc": doc_id,
                        "section": sec_idx,
                        "pos": pos,
                    }
                )
                pos += 1
    return children


def small_to_big(docs, query, k=4, window=None, max_tokens=None):
    """Match on single sentences, then return their enclosing sections or windows."""
    children = make_children(docs)

    # Precompute flat sentence lists and section spans per document
    doc_sentences = {}
    section_spans = {}
    for doc in docs:
        doc_id = doc["id"]
        sentences = []
        pos = 0
        for sec_idx, section in enumerate(doc["sections"]):
            sec_sents = section["sentences"]
            if sec_sents:
                section_spans[(doc_id, sec_idx)] = (pos, pos + len(sec_sents) - 1)
                sentences.extend(sec_sents)
                pos += len(sec_sents)
        doc_sentences[doc_id] = sentences

    # Score children, drop 0s, keep top k (Python's Timsort preserves child order on ties)
    scored = []
    for child in children:
        score = similarity(query, child["text"])
        if score > 0:
            scored.append((score, child))
    scored.sort(key=lambda item: item[0], reverse=True)
    kept = [child for _, child in scored[:k]]

    results = []
    returned_spans = {}
    total_tokens = 0

    for child in kept:
        doc_id = child["doc"]
        pos = child["pos"]

        # Skip if this sentence is already covered by a returned passage
        if any(first <= pos <= last for first, last in returned_spans.get(doc_id, ())):
            continue

        if window is None:
            first, last = section_spans[(doc_id, child["section"])]
        else:
            last_idx = len(doc_sentences[doc_id]) - 1
            first = max(0, pos - window)
            last = min(last_idx, pos + window)

        text = " ".join(doc_sentences[doc_id][first : last + 1])

        if max_tokens is not None:
            tokens = count_tokens(text)
            if total_tokens + tokens > max_tokens:
                continue
            total_tokens += tokens

        results.append({"doc": doc_id, "span": (first, last), "text": text})
        returned_spans.setdefault(doc_id, []).append((first, last))

    return results

