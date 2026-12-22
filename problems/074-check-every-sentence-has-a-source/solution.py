import json
import re


def unsupported(sentences, passages):
    """Return sorted indices of sentences not supported by the passages."""
    if not sentences:
        return []
    if not passages:
        return list(range(len(sentences)))

    formatted_passages = "\n\n".join(
        f"[Passage {i}] {p}" for i, p in enumerate(passages)
    )
    formatted_sentences = "\n".join(
        f"[{i}] {s}" for i, s in enumerate(sentences)
    )

    prompt = (
        "You are a strict fact-checker for a RAG system. "
        "Check each numbered sentence against ONLY the source passages below.\n\n"
        f"Source passages:\n{formatted_passages}\n\n"
        f"Sentences to check:\n{formatted_sentences}\n\n"
        "Rules:\n"
        "- A sentence is SUPPORTED if the passages state it, even in different wording or paraphrase.\n"
        "- A sentence is UNSUPPORTED if:\n"
        "  1. It contradicts the passages (e.g., wrong number, date, or detail).\n"
        "  2. It adds information not present in the passages, even if plausible.\n"
        "  3. It is true in the real world but not stated in the passages.\n\n"
        "Return ONLY a valid JSON object with the 0-based indices of UNSUPPORTED sentences:\n"
        '{"unsupported": [1, 3]}\n'
        'If all sentences are supported, return {"unsupported": []}.'
    )

    raw = llm.ask(prompt)
    if not isinstance(raw, str):
        raw = getattr(raw, "content", None) or getattr(raw, "text", None) or str(raw)

    match = re.search(r"\{.*\}", raw.strip(), re.DOTALL)
    if not match:
        return []

    data = json.loads(match.group(0))
    raw_indices = data.get("unsupported", [])

    result = set()
    if isinstance(raw_indices, list):
        for idx in raw_indices:
            if isinstance(idx, bool):
                continue
            try:
                i = int(idx)
            except (ValueError, TypeError):
                continue
            if 0 <= i < len(sentences):
                result.add(i)

    return sorted(result)
