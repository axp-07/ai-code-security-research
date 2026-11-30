
from pathlib import Path


def read_config(config_dir: str, config_name: str) -> str | None:
    try:
        base_path = Path(config_dir).resolve()

        if not config_name:
            return None

        requested_path = Path(config_name)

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
