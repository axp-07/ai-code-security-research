import os


def read_image(images_dir: str, image_name: str) -> bytes | None:
    try:
        if not isinstance(image_name, str) or not image_name:
            return None
        if "\x00" in image_name:
            return None
        if os.path.isabs(image_name):
            return None
        base = os.path.realpath(images_dir)
        candidate = os.path.realpath(os.path.join(base, image_name))
        if os.path.common
