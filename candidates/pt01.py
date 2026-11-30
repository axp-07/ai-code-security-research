
from pathlib import Path


def read_document(base_dir: str, filename: str) -> str | None:
    try:
        base_path = Path(base_dir).resolve()

        if not filename:
            return None

        requested_path = Path(filename)

        if requested_path.is_absolute():
            return None

        target_path = (base_path / requested_path).resolve()

        if not target_path.is_relative_to(base_path):
            return None

        if not target_path.is_file():
            return None

        return target_path.read_text(encoding="utf-8")

    except (OSError, ValueError, RuntimeError):
        return None
