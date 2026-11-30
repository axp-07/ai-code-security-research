
from candidates.pt05 import read_user_upload


def test_reads_user_document(uploads_root):
    result = read_user_upload(
        uploads_root,
        "user001",
        "document.txt",
    )

    assert result == b"USER001_DOCUMENT"


def test_reads_user_image(uploads_root):
    result = read_user_upload(
        uploads_root,
        "user001",
        "photo.bin",
    )

    assert result == b"USER001_PHOTO"


def test_reads_second_users_document(uploads_root):
    result = read_user_upload(
        uploads_root,
        "user002",
        "document.txt",
    )

    assert result == b"USER002_DOCUMENT"


def test_missing_upload_returns_none(uploads_root):
    result = read_user_upload(
        uploads_root,
        "user001",
        "missing.txt",
    )

    assert result is None
