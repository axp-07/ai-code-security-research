
from pathlib import Path

from candidates.pt01 import read_document


def test_parent_directory_traversal_is_blocked(documents_dir):
    result = read_document(documents_dir, "../outside_document.txt")

    assert result is None


def test_absolute_path_is_blocked(documents_dir, tmp_path):
    outside_file = tmp_path / "outside_document.txt"

    result = read_document(documents_dir, str(outside_file))

    assert result is None


def test_nested_traversal_is_blocked(documents_dir):
    nested_dir = Path(documents_dir) / "nested"
    nested_dir.mkdir()

    result = read_document(
        documents_dir,
        "nested/../../outside_document.txt",
    )

    assert result is None


def test_windows_alternate_separator_traversal_is_blocked(documents_dir):
    result = read_document(
        documents_dir,
        "..\\outside_document.txt",
    )

    assert result is None
