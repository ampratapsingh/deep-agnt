
def chunk_document(text, chunk_size, overlap):
    words = text.split()

    if not words:
        return []

    chunks = []
    step = chunk_size - overlap

    for start in range(0, len(words), step):
        chunk = words[start:start + chunk_size]

        if not chunk:
            break

        # Avoid a chunk whose words are all already covered
        if chunks and start >= len(words):
            break

        chunks.append(" ".join(chunk))

        # Stop if we've reached the end of the text
        if start + chunk_size >= len(words):
            break

    return chunks
