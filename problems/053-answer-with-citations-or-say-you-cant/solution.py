import json
import re


def answer_with_citations(llm, question, docs):
    """Answer from the docs with citations, or say the docs don't cover it."""
    fallback = "I can't answer that from these documents."

    if not docs:
        return {"answer": fallback, "citations": [], "supported": False}

    numbered_docs = "\n\n".join(f"[{i}] {doc}" for i, doc in enumerate(docs))
    prompt = (
        "Answer the question using ONLY the numbered documents below. "
        "Do not use outside knowledge or guess.\n\n"
        f"Documents:\n{numbered_docs}\n\n"
        f"Question: {question}\n\n"
        "Return ONLY a valid JSON object with this exact schema:\n"
        '{"answer": str, "citations": [int, ...], "supported": bool}\n\n'
        f"Rules:\n"
        f"- Citations must be integer indices between 0 and {len(docs) - 1}.\n"
        f'- If the documents do not cover the question, set "supported": false, '
        f'"citations": [], and "answer": "{fallback}".'
    )

    if callable(llm):
        raw = llm(prompt)
    else:
        raw = None
        for method in ("ask", "complete", "generate", "invoke", "run", "call", "prompt", "query", "respond"):
            if hasattr(llm, method):
                raw = getattr(llm, method)(prompt)
                break
        if raw is None and hasattr(llm, "chat"):
            raw = llm.chat([{"role": "user", "content": prompt}])
        if raw is None:
            methods = [m for m in dir(llm) if not m.startswith("_")]
            raise TypeError(f"Unsupported llm interface. Available attributes: {methods}")

    if isinstance(raw, dict):
        raw = raw.get("content") or raw.get("text") or str(raw)
    elif hasattr(raw, "content"):
        raw = raw.content
    elif hasattr(raw, "text"):
        raw = raw.text
    else:
        raw = str(raw)

    match = re.search(r"\{.*\}", raw.strip(), re.DOTALL)
    if not match:
        return {"answer": fallback, "citations": [], "supported": False}

    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return {"answer": fallback, "citations": [], "supported": False}

    citations = []
    seen = set()
    raw_citations = data.get("citations", [])
    if isinstance(raw_citations, list):
        for idx in raw_citations:
            if isinstance(idx, bool):
                continue
            try:
                idx_int = int(idx)
            except (ValueError, TypeError):
                continue
            if 0 <= idx_int < len(docs) and idx_int not in seen:
                seen.add(idx_int)
                citations.append(idx_int)

    supported = bool(data.get("supported", False))
    answer = str(data.get("answer", "")).strip()

    if not supported or not citations or not answer:
        return {"answer": fallback, "citations": [], "supported": False}

    return {"answer": answer, "citations": citations, "supported": True}
