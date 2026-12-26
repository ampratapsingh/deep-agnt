def _extract_text(raw):
    if isinstance(raw, str):
        return raw
    return getattr(raw, "content", None) or getattr(raw, "text", None) or str(raw)


def needs_search(message):
    """Return True if answering the message requires the company handbook, else False."""
    prompt = (
        "You are a router for an internal company staff assistant.\n"
        "Decide whether the user's message requires looking up the company handbook "
        "(internal policies, HR, leave, expenses, IT support, office procedures, "
        "benefits, equipment, contacts, or workplace rules).\n\n"
        "Answer NO for:\n"
        "- Greetings, thanks, goodbyes, or small talk\n"
        "- Math or arithmetic calculations\n"
        "- Writing, editing, translating, or rephrasing text\n"
        "- General world knowledge or facts not specific to this company\n\n"
        "Answer YES for:\n"
        "- Anything about company policies, procedures, internal contacts, benefits, "
        "IT/equipment issues, or workplace rules (even without a question mark).\n\n"
        f"Message: {message}\n\n"
        "Reply with a single word: YES or NO."
    )
    reply = _extract_text(llm.ask(prompt)).strip().lower()
    return reply.startswith("yes")


def respond(message):
    """Route the message: retrieve from the handbook only when needed, then answer in one sentence."""
    searched = needs_search(message)

    if searched:
        notes = retrieve(message)
        if isinstance(notes, str):
            context = notes
        else:
            context = "\n\n".join(
                n["text"] if isinstance(n, dict) and "text" in n else str(n)
                for n in notes
            )
        prompt = (
            "Answer the user's message in ONE clear sentence using ONLY the handbook notes below.\n\n"
            f"Handbook notes:\n{context}\n\n"
            f"User message: {message}"
        )
    else:
        prompt = (
            "Respond to the user's message directly in ONE clear sentence.\n\n"
            f"User message: {message}"
        )

    answer = _extract_text(llm.ask(prompt)).strip()
    return {"searched": searched, "answer": answer}
