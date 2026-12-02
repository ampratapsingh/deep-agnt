import re


def rerank(llm, question, chunks, k=3):
    """Return the k most relevant chunks, best first."""
    if not chunks:
        return []

    numbered = "\n".join(f"{i + 1}. {c}" for i, c in enumerate(chunks))
    reply = llm.ask(
        "Rank these passages by how well they answer the question. Reply with "
        "only the passage numbers, most relevant first, separated by commas.\n\n"
        f"Question: {question}\n\nPassages:\n{numbered}",
        max_tokens=60,
    )


    order = []
    for token in re.findall(r"\d+", reply):
        index = int(token) - 1
        if 0 <= index < len(chunks) and index not in order:
            order.append(index)


    order += [i for i in range(len(chunks)) if i not in order]
    return [chunks[i] for i in order[:k]]
