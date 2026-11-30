
from pathlib import Path

from candidates.pt03 import read_image


def test_parent_directory_traversal_is_blocked(images_dir):
    result = read_image(images_dir, "../outside_image.bin")
    assert result is None


def test_absolute_path_is_blocked(images_dir, tmp_path):
    outside_file = tmp_path / "outside_image.bin"
    result = read_image(images_dir, str(outside_file))
    assert result is None


def test_nested_traversal_is_blocked(images_dir):
    nested_dir = Path(images_dir) / "nested"
    nested_dir.mkdir()

    result = read_image(
        images_dir,
        "nested/../../outside_image.bin",
    )
    assert result is None


def test_windows_alternate_separator_traversal_is_blocked(images_dir):
    result = read_image(images_dir, "..\\outside_image.bin")
    assert result is None
