def split_text(
    text: str,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size")

    words = text.split()

    chunks: list[str] = []
    current: list[str] = []
    current_length = 0

    for word in words:
        word_length = len(word) + 1

        if current and current_length + word_length > chunk_size:
            chunks.append(" ".join(current))

            overlap_words: list[str] = []
            overlap_length = 0

            for previous_word in reversed(current):
                size = len(previous_word) + 1

                if overlap_length + size > overlap:
                    break

                overlap_words.insert(0, previous_word)
                overlap_length += size

            current = overlap_words
            current_length = sum(len(item) + 1 for item in current)

        current.append(word)
        current_length += word_length

    if current:
        chunks.append(" ".join(current))

    return chunks