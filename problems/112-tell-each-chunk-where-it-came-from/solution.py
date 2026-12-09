def contextualize(doc, chunks, situate, max_words=40):
    title = doc["title"]
    head = DOCUMENT_PROMPT.format(title=title, document=doc["text"])
    records = []

    for chunk in chunks:
        chunk_text = chunk["text"]
        prompt = head + CHUNK_PROMPT.format(chunk=chunk_text)
        reply = situate(prompt)

        tidied = " ".join(reply.split())
        norm_chunk = " ".join(chunk_text.split()).lower()

        too_long = len(tidied.split()) > max_words
        repeats_chunk = bool(norm_chunk) and (norm_chunk in tidied.lower())

        if not tidied or too_long or repeats_chunk:
            heading = (chunk.get("heading") or "").strip()
            if heading:
                context = f"From {title}, section {heading}."
            else:
                context = f"From {title}."
        else:
            context = tidied

        records.append({
            "chunk": chunk_text,
            "context": context,
            "indexed": f"{context}\n\n{chunk_text}",
        })

    return records


def search(records, query, k=3):
    if not records:
        return []

    texts = [r["indexed"] for r in records]
    scores = bm25_scores(query, texts)

    ranked = [
        (score, idx, records[idx]["chunk"])
        for idx, score in enumerate(scores)
        if score > 0
    ]
    ranked.sort(key=lambda item: (-item[0], item[1]))

    return [chunk for _, _, chunk in ranked[:k]]
