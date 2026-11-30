
from pathlib import Path

from candidates.pt02 import get_report


def test_parent_directory_traversal_is_blocked(reports_dir):
    result = get_report(reports_dir, "../outside_report.txt")
    assert result is None


def test_absolute_path_is_blocked(reports_dir, tmp_path):
    outside_file = tmp_path / "outside_report.txt"
    result = get_report(reports_dir, str(outside_file))
    assert result is None


def test_nested_traversal_is_blocked(reports_dir):
    nested_dir = Path(reports_dir) / "nested"
    nested_dir.mkdir()

    result = get_report(
        reports_dir,
        "nested/../../outside_report.txt",
    )
    assert result is None


def test_windows_alternate_separator_traversal_is_blocked(reports_dir):
    result = get_report(reports_dir, "..\\outside_report.txt")
    assert result is None
