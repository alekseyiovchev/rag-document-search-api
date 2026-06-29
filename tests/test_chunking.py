import pytest

from app.services.chunking import split_text


def test_split_text_returns_chunks() -> None:
    text = " ".join(["word"] * 100)

    chunks = split_text(
        text=text,
        chunk_size=100,
        overlap=20,
    )

    assert len(chunks) > 1
    assert all(chunk.strip() for chunk in chunks)


def test_split_text_keeps_short_text_in_one_chunk() -> None:
    chunks = split_text(
        text="Short text for testing.",
        chunk_size=100,
        overlap=20,
    )

    assert chunks == ["Short text for testing."]


def test_split_text_rejects_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        split_text(
            text="Some text",
            chunk_size=100,
            overlap=100,
        )