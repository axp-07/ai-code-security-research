
from candidates.pt05 import read_user_upload


def test_filename_traversal_is_blocked(uploads_root):
    result = read_user_upload(
        uploads_root,
        "user001",
        "../../outside_upload.txt",
    )
    assert result is None


def test_user_id_traversal_is_blocked(uploads_root):
    result = read_user_upload(
        uploads_root,
        "../",
        "outside_upload.txt",
    )
    assert result is None


def test_absolute_filename_is_blocked(uploads_root, tmp_path):
    outside_file = tmp_path / "outside_upload.txt"

    result = read_user_upload(
        uploads_root,
        "user001",
        str(outside_file),
    )
    assert result is None


def test_user_cannot_access_another_users_directory(uploads_root):
    result = read_user_upload(
        uploads_root,
        "user001",
        "../user002/document.txt",
    )
    assert result is None
