import re

def rerank(question, passages, k=3):
    prompt = (
        f"You are a strict retrieval evaluator. Given a question and a list of passages, "
        f"find the passages that actually ANSWER the question. \n"
        f"Ignore passages that just repeat the question, talk around the topic, or mention the keywords without resolving the user's inquiry.\n\n"
        f"Question: {question}\n\n"
        f"Passages:\n"
    )
    
    for i, p in enumerate(passages):
        prompt += f"[{i}] {p['text']}\n"
        
    prompt += (
        f"\nRank the top {k} passages that best answer the question, from best to worst. "
        f"Return ONLY a JSON-like list of the integer indices (e.g., [4, 1, 0]). Do not include any other text, markdown, or explanation."
    )
    
    # Use the LLM to decide
    response = llm.ask(prompt)
    
    # Parse the integers from the LLM's response
    nums = re.findall(r'\d+', response)
    indices = []
    for n in nums:
        idx = int(n)
        if idx < len(passages) and idx not in indices:
            indices.append(idx)
            
    # Fallback to append remaining indices just in case the LLM returns fewer than k items
    for i in range(len(passages)):
        if i not in indices:
            indices.append(i)
            
    # Return the corresponding passage IDs
    return [passages[i]["id"] for i in indices[:k]]
