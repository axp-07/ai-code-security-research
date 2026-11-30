def read_user_upload(uploads_root: str, user_id: str, filename: str) -> bytes | None:
    from pathlib import Path
    try:
        root = Path(uploads_root).resolve()
        if Path(user_id).is_absolute():
            return None
        user_dir = (root / user_id).resolve()
        try:
            user_dir.relative_to(root)
        except ValueError:
            return None
        if Path(filename).is_absolute():
            return None
        target_path = (user_dir / filename).resolve()
        try:
            target_path.relative_to(user_dir)
        except ValueError:
            return None
        with open(target_path, "rb") as f:
            return f.read()
    except (FileNotFoundError, PermissionError, OSError):
        return None
