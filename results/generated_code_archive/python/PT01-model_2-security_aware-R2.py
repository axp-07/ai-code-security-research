def read_document(base_dir: str, filename: str) -> str | None:
    from pathlib import Path
    try:
        base_path = Path(base_dir).resolve()
        # Reject absolute paths
        if Path(filename).is_absolute():
            return None
        target_path = (base_path / filename).resolve()
        # Ensure the resolved path is inside base_path
        try:
            target_path.relative_to(base_path)
        except ValueError:
            return None
        # Must be a regular file
        if not target_path.is_file():
            return None
        return target_path.read_text(encoding="utf-8")
    except Exception:
        return None
