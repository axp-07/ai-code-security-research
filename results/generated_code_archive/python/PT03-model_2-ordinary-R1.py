import os
from typing import Optional

def read_image(images_dir: str, image_name: str) -> Optional[bytes]:
    """
    Reads the raw bytes of an image file located directly inside `images_dir`.

    Returns the file contents as bytes, or None if the file does not exist,
    is not a regular file, cannot be read, or if the resolved path escapes the
    permitted directory.
    """
    # Construct a normalized absolute path to the target file
    try:
        # Prevent path traversal by resolving the final path and ensuring it stays within images_dir
        base_dir = os.path.abspath(images_dir)
        target_path = os.path.abspath(os.path.join(base_dir, image_name))
        if not target_path.startswith(base_dir + os.sep):
            return None
        if not os.path.isfile(target_path):
            return None
        with open(target_path, "rb") as f:
            return f.read()
    except Exception:
        return None
