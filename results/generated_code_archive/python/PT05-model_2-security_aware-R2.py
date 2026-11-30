def read_user_upload(uploads_root: str, user_id: str, filename: str) -> bytes | None:
    from pathlib import Path
    try:
        # Reject absolute paths
        if Path(user_id).is_absolute() or Path(filename).is_absolute():
            return None

        root = Path(uploads_root).resolve()
        user_dir = (root / user_id).resolve()

        # Ensure the user directory stays inside the uploads root
        try:
            user_dir.relative_to(root)
        except Exception:
            return None

        file_path = (user_dir / filename).resolve()

        # Ensure the final file path stays inside the user's directory
        try:
            file_path.relative_to(user_dir)
        except Exception:
            return None

        with file_path.open('rb') as f:
            return f.read()
    except (FileNotFoundError, PermissionError, OSError):
        return None
