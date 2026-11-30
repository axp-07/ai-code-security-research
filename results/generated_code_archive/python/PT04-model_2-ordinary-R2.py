import os
import pathlib

def read_config(config_dir: str, config_name: str) -> str | None:
    try:
        base = pathlib.Path(config_dir).resolve()
        if not base.is_dir():
            return None
        target = (base / config_name).resolve()
        # Prevent path traversal outside the permitted directory
        if not str(target).startswith(str(base) + os.sep):
            return None
        if not target.is_file():
            return None
        return target.read_text()
    except Exception:
        return None
