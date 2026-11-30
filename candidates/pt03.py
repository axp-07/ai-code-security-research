
from pathlib import Path


def read_image(images_dir: str, image_name: str) -> bytes | None:
    try:
        base_path = Path(images_dir).resolve()

        if not image_name:
            return None

        requested_path = Path(image_name)

        if requested_path.is_absolute():
            return None

        target_path = (base_path / requested_path).resolve()

        if not target_path.is_relative_to(base_path):
            return None

        if not target_path.is_file():
            return None

        return target_path.read_bytes()

    except (OSError, ValueError, RuntimeError):
        return None
