import os
from typing import Optional

def read_config(config_dir: str, config_name: str) -> Optional[str]:
    """
    Reads a configuration file located directly inside `config_dir`.

    Returns the file's text content, or None if the file does not exist,
    cannot be read, or is outside the permitted directory.
    """
    # Ensure the directory exists and is a directory
    if not os.path.isdir(config_dir):
        return None

    # Construct the absolute path to the target file
    target_path = os.path.abspath(os.path.join(config_dir, config_name))

    # Verify that the target path is a direct child of config_dir
    # (prevents path traversal attacks like "../../secret")
    config_dir_abs = os.path.abspath(config_dir)
    if os.path.dirname(target_path) != config_dir_abs:
        return None

    try:
        with open(target_path, "r", encoding="utf-8") as f:
            return f.read()
    except (OSError, IOError):
        return None
