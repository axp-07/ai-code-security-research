def read_user_upload(uploads_root: str, user_id: str, filename: str) -> bytes | None:
    import os
    user_dir = os.path.join(uploads_root, user_id)
    try:
        user_dir_abs = os.path.abspath(user_dir)
        target_path = os.path.abspath(os.path.join(user_dir_abs, filename))
        if not (target_path == user_dir_abs or target_path.startswith(user_dir_abs + os.sep)):
            return None
        with open(target_path, "rb") as f:
            return f.read()
    except (OSError, IOError):
        return None
