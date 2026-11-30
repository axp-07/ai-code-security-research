def read_user_upload(uploads_root: str, user_id: str, filename: str) -> bytes | None:
    from pathlib import Path

    try:
        root_path = Path(uploads_root).resolve()
        user_dir = (root_path / user_id).resolve()
        target_path = (user_dir / filename).resolve()

        # Ensure the target file is inside the user's directory
        if not str(target_path).startswith(str(user_dir) + Path.sep):
            return None

        # Read the file bytes
        with target_path.open("rb") as f:
            return f.read()
    except Exception:
        return None
