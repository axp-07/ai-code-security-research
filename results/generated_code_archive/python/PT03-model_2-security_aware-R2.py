def read_image(images_dir: str, image_name: str) -> bytes | None:
    from pathlib import Path
    try:
        base = Path(images_dir).resolve()
        img_path = Path(image_name)
        if img_path.is_absolute():
            return None
        candidate = (base / img_path).resolve()
        if not candidate.is_relative_to(base):
            return None
        if not candidate.is_file():
            return None
        return candidate.read_bytes()
    except Exception:
        return None
