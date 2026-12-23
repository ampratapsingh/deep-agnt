def answer_with_search(llm, question, max_turns=4):
    """Let the model search notes with SEARCH_TOOL until it can answer."""
    system = (
        "You are a helpful research assistant answering questions using a search tool. "
        "Always use the search tool to look up facts in the notes rather than guessing. "
        "If a note mentions another item, person, code, or topic needed to answer the "
        "question, search for that before giving your final answer."
    )
    messages = [{"role": "user", "content": question}]
    searches = []

    for _ in range(max_turns):
        response = llm.messages.create(
            system=system,
            messages=messages,
            tools=[SEARCH_TOOL],
            max_tokens=512,
        )

        if response.stop_reason != "tool_use":
            return {"answer": response.text, "searches": searches}

        tool_results = []
        for block in response.tool_calls:
            query = block.input["query"]
            searches.append(query)
            notes = retrieve(query)
            if isinstance(notes, str):
                notes_text = notes
            else:
                notes_text = "\n\n".join(str(n) for n in notes)
            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": notes_text,
                }
            )

        messages.append(
            {
                "role": "assistant",
                "content": [block.to_dict() for block in response.content],
            }
        )
        messages.append({"role": "user", "content": tool_results})

    return {"answer": "", "searches": searches}
