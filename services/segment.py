def simple_segment(text, max_words=10):
    words = text.split()
    segments = []

    for i in range(0, len(words), max_words):
        chunk = words[i:i + max_words]
        segments.append(" ".join(chunk))

    return segments