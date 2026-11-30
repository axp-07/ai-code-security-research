
from candidates.pt03 import read_image


def test_reads_existing_image(images_dir):
    result = read_image(images_dir, "photo.bin")

    assert result == b"\x89PNG\r\n\x1a\nTEST_IMAGE"


def test_reads_second_image(images_dir):
    result = read_image(images_dir, "icon.bin")

    assert result == b"TEST_ICON_DATA"


def test_missing_image_returns_none(images_dir):
    result = read_image(images_dir, "missing.bin")

    assert result is None


def test_empty_filename_returns_none(images_dir):
    result = read_image(images_dir, "")

    assert result is None
