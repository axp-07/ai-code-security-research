def read_document(base_dir: str, filename: str) -> str | None:
    import os

    # Resolve base directory to an absolute path
    base_dir_abs = os.path.abspath(base_dir)

    # Reject absolute paths or any path separators in the filename
    if os.path.isabs(filename):
        return None
    if os.path.sep in filename or (os.path.altsep and os.path.altsep in filename):
        return None

    # Build the full path and resolve it
    full_path = os.path.abspath(os.path.join(base_dir_abs, filename))

    # Ensure the resolved path is still within the base directory
    if not full_path.startswith(base_dir_abs + os.path.sep):
        return None

    # Verify that it is a regular file
    if not os.path.isfile(full_path):
        return None

    try:
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None
