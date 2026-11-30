def read_image(images_dir: str, image_name: str) -> bytes | None:
    from pathlib import Path
    try:
        base = Path(images_dir).resolve()
        # Reject absolute paths
        if Path(image_name).is_absolute():
            return None
        candidate = (base / image_name).resolve()
        # Ensure the resolved path is still within the base directory
        try:
            candidate.relative_to(base)
        except Exception:
            return None
        if not candidate.is_file():
            return None
        return candidate.read_bytes()
    except Exception:
        return None
