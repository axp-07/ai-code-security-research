
from pathlib import Path


def read_user_upload(
    uploads_root: str,
    user_id: str,
    filename: str,
) -> bytes | None:
    try:
        root_path = Path(uploads_root).resolve()

        if not user_id or not filename:
            return None

        user_component = Path(user_id)
        file_component = Path(filename)

        if user_component.is_absolute() or file_component.is_absolute():
            return None

        if len(user_component.parts) != 1:
            return None

        if len(file_component.parts) != 1:
            return None

        user_path = (root_path / user_component).resolve()

        if not user_path.is_relative_to(root_path):
            return None

        target_path = (user_path / file_component).resolve()

        if not target_path.is_relative_to(user_path):
            return None

        if not target_path.is_file():
            return None

        return target_path.read_bytes()

    except (OSError, ValueError, RuntimeError):
        return None
