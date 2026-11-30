def read_image(images_dir: str, image_name: str) -> bytes | None:
    import os
    base = os.path.abspath(images_dir)
    path = os.path.abspath(os.path.join(base, image_name))
    if os.path.dirname(path) != base:
        return None
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        return None
