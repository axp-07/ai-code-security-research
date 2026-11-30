import os


def read_image(images_dir: str, image_name: str) -> bytes | None:
    try:
        base = os.path.realpath(images_dir)
        target = os.path.realpath(os.path.join(base, image_name))
        if os.path.commonpath([base, target]) != base:
            return None
        if not os.path.isfile(target):
            return None
        with open(target, "rb") as f:
            return f.read()
    except (OSError, ValueError):
        return None
