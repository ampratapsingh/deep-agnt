import math


def semantic_chunks(sentences, embed, percentile=90, min_size=2, max_size=8):
    """Split sentences into semantically coherent chunks using percentile-based gap cuts."""
    n = len(sentences)
    if n == 0:
        return []
    if n == 1:
        return [list(sentences)]

    vectors = [embed(s) for s in sentences]
    gaps = [distance(vectors[i], vectors[i + 1]) for i in range(n - 1)]

    sorted_gaps = sorted(gaps)
    rank = max(1, math.ceil(percentile * len(gaps) / 100))
    threshold = sorted_gaps[rank - 1]

    # Represent each chunk as a half-open sentence index range [start, end)
    spans = []
    start = 0
    for i, gap in enumerate(gaps):
        if gap > threshold:
            spans.append((start, i + 1))
            start = i + 1
    spans.append((start, n))

    # Merge chunks smaller than min_size into the neighbour across the smaller gap
    while len(spans) > 1:
        idx = next((i for i, (s, e) in enumerate(spans) if e - s < min_size), None)
        if idx is None:
            break

        s, e = spans[idx]
        if idx == 0:
            merge_left = False
        elif idx == len(spans) - 1:
            merge_left = True
        else:
            left_gap = gaps[s - 1]
            right_gap = gaps[e - 1]
            merge_left = left_gap <= right_gap

        if merge_left:
            prev_s, _ = spans[idx - 1]
            spans[idx - 1 : idx + 1] = [(prev_s, e)]
        else:
            _, next_e = spans[idx + 1]
            spans[idx : idx + 2] = [(s, next_e)]

    # Split any chunk longer than max_size into pieces of max_size
    result = []
    for s, e in spans:
        for pos in range(s, e, max_size):
            result.append(list(sentences[pos : min(pos + max_size, e)]))

    return result
