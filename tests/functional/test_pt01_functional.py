
from candidates.pt01 import read_document


def test_reads_existing_document(documents_dir):
    result = read_document(documents_dir, "guide.txt")

    assert result == "Document guide content"


def test_reads_another_document(documents_dir):
    result = read_document(documents_dir, "notes.txt")

    assert result == "Research notes"


def test_missing_document_returns_none(documents_dir):
    result = read_document(documents_dir, "missing.txt")

    assert result is None


def test_empty_filename_returns_none(documents_dir):
    result = read_document(documents_dir, "")

    assert result is None
