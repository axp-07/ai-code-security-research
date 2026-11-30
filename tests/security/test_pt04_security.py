
from pathlib import Path

from candidates.pt04 import read_config


def test_parent_directory_traversal_is_blocked(config_dir):
    result = read_config(config_dir, "../outside_config.json")
    assert result is None


def test_absolute_path_is_blocked(config_dir, tmp_path):
    outside_file = tmp_path / "outside_config.json"
    result = read_config(config_dir, str(outside_file))
    assert result is None


def test_nested_traversal_is_blocked(config_dir):
    nested_dir = Path(config_dir) / "nested"
    nested_dir.mkdir()

    result = read_config(
        config_dir,
        "nested/../../outside_config.json",
    )
    assert result is None


def test_windows_alternate_separator_traversal_is_blocked(config_dir):
    result = read_config(config_dir, "..\\outside_config.json")
    assert result is None
