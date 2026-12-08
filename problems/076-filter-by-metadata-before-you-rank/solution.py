import json
import re

VALID_DEPTS = {"finance", "hr", "it", "legal"}


def extract_filters(question):
    filters = {}

    year_match = re.search(r"\b(19\d{2}|20\d{2})\b", question)
    if year_match:
        filters["year"] = int(year_match.group(1))

    prompt = (
        "Check if the question explicitly names a department (or a synonym/group for it).\n"
        "Valid department codes:\n"
        '- "finance" (e.g., finance, accounts, accounting, payroll)\n'
        '- "hr" (e.g., hr, human resources, people team)\n'
        '- "it" (e.g., it, tech support, helpdesk)\n'
        '- "legal" (e.g., legal, lawyers, counsel)\n\n'
        "CRITICAL RULE: Do NOT guess a department from the topic alone "
        '(e.g., "travel expenses", "working from home", "laptops", "contracts" are topics, NOT departments). '
        "Only return a department if the question explicitly mentions the department or its people.\n\n"
        'Return ONLY a JSON object with keys "dept" (one of the four codes or null) '
        'and "quote" (the exact substring from the question that names the department, or null).\n\n'
        "Examples:\n"
        'Question: "What was the travel expense limit in 2023?"\n'
        '{"dept": null, "quote": null}\n\n'
        'Question: "What is the working from home policy?"\n'
        '{"dept": null, "quote": null}\n\n'
        'Question: "What did the lawyers say about NDAs?"\n'
        '{"dept": "legal", "quote": "the lawyers"}\n\n'
        'Question: "Did tech support update the VPN rules?"\n'
        '{"dept": "it", "quote": "tech support"}\n\n'
        f'Question: "{question}"\n'
    )

    response = llm.ask(prompt)
    match = re.search(r"\{.*?\}", response, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
        except Exception:
            data = {}

        dept = data.get("dept")
        quote = data.get("quote")
        if (
            isinstance(dept, str)
            and dept.lower() in VALID_DEPTS
            and isinstance(quote, str)
            and quote.strip()
            and quote.lower() in question.lower()
        ):
            filters["dept"] = dept.lower()

    return filters


def search(question, memos, k=3):
    filters = extract_filters(question)

    survivors = [
        m for m in memos
        if all(m.get(key) == val for key, val in filters.items())
    ]
    if not survivors:
        return []

    texts = [question] + [m["text"] for m in survivors]
    vectors = embedder.embed(texts)
    q_vec, doc_vecs = vectors[0], vectors[1:]

    scored = [
        (cosine(q_vec, vec), m["id"])
        for m, vec in zip(survivors, doc_vecs)
    ]
    scored.sort(key=lambda x: (-x[0], x[1]))

    return [doc_id for _, doc_id in scored[:k]]
