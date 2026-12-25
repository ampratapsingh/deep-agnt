def _extract_text(raw):
    if isinstance(raw, str):
        return raw
    return getattr(raw, "content", None) or getattr(raw, "text", None) or str(raw)


def disagree(question, a, b):
    """Return True if notes a and b give different answers to the question."""
    text_a = a["text"] if isinstance(a, dict) else str(a)
    text_b = b["text"] if isinstance(b, dict) else str(b)

    prompt = (
        "Compare two notes with respect to a question.\n\n"
        f"Question: {question}\n\n"
        f"Note A: {text_a}\n"
        f"Note B: {text_b}\n\n"
        "Do Note A and Note B give different or conflicting answers to the question?\n"
        "Rules:\n"
        "- Answer YES only if BOTH notes answer the question and their answers disagree or contradict each other.\n"
        "- Answer NO if they agree (even if phrased differently).\n"
        "- Answer NO if either note does not answer the question at all.\n\n"
        "Reply with a single word: YES or NO."
    )

    reply = _extract_text(llm.ask(prompt)).strip().lower()
    return reply.startswith("yes")


def pick(notes):
    """Pick the most trustworthy note: policy over chat, then latest date."""
    return max(
        notes,
        key=lambda n: (1 if n["source"] == "policy" else 0, n["date"]),
    )


def resolve(question, notes):
    """Pick the trusted note, check for conflicts, and answer from the chosen note only."""
    chosen_note = pick(notes)
    others = [n for n in notes if n["id"] != chosen_note["id"]]

    conflict = any(disagree(question, chosen_note, other) for other in others)

    source_label = "official policy handbook" if chosen_note["source"] == "policy" else "chat"
    if conflict:
        attribution = (
            f"Because sources conflict, explicitly state in your sentence that you are going by "
            f"the {source_label} from {chosen_note['date']}."
        )
    else:
        attribution = ""

    prompt = (
        "Answer the question in ONE clear sentence using ONLY the note below.\n"
        f"{attribution}\n\n"
        f"Source: {source_label}\n"
        f"Date: {chosen_note['date']}\n"
        f"Note: {chosen_note['text']}\n\n"
        f"Question: {question}"
    )

    answer = _extract_text(llm.ask(prompt)).strip()
    return {
        "answer": answer,
        "chosen": chosen_note["id"],
        "conflict": conflict,
    }
