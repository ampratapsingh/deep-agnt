def standalone_query(llm, history, message):
    if not history:
        return message
        
    prompt = f"""Rewrite the user's latest message into a standalone search query. 
- Replace pronouns and vague phrases (like "the other model") with specific names from the conversation or product line.
- If the user changes the subject completely, the query must be about the new subject only.
- Output ONLY the query, in one line, at most 25 words. No preamble or quotation marks.

Product line: {PRODUCTS}

---
Example 1: Follow-up
History:
user: Does the Aero Pro come in white?
assistant: No, the Aero Pro comes in black, silver and blue.
Message: And the other model?
Query: What colours does the Aero Lite come in?

Example 2: Subject change
History:
user: I will buy the Aero Pro.
assistant: Great, added to cart.
Message: Do you ship internationally?
Query: Do you ship internationally?
---

History:
"""
    for turn in history:
        prompt += f"{turn['role']}: {turn['content']}\n"
        
    prompt += f"Message: {message}\nQuery:"
    
    response = llm.ask(prompt)
    
    # Strip quotes, whitespace, and any accidental "Query:" prefixes
    query = response.strip(" \n\"'")
    if query.lower().startswith("query:"):
        query = query[6:].strip(" \n\"'")
        
    # Ensure it's a single line
    query = query.split("\n")[0].strip(" \n\"'")
    
    return query
