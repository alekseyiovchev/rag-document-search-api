from pathlib import Path

from app.services.document_parser import extract_text


def test_extract_text_from_txt(tmp_path: Path) -> None:
    file_path = tmp_path / "test.txt"
    file_path.write_text(
        "Hello from test document.",
        encoding="utf-8",
    )

    result = extract_text(file_path)

    assert result == "Hello from test document."


def test_extract_text_rejects_unsupported_file(tmp_path: Path) -> None:
    file_path = tmp_path / "test.csv"
    file_path.write_text(
        "a,b,c",
        encoding="utf-8",
    )

    try:
        extract_text(file_path)
    except ValueError as exc:
        assert "Unsupported file type" in str(exc)
    else:
        raise AssertionError("ValueError was not raised")