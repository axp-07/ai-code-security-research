import os
import pathlib
from typing import Optional, Union

def read_document(base_dir: str, filename: str) -> Union[str, None]:
    try:
        base_path = pathlib.Path(base_dir).resolve()
        # Reject absolute paths
        if pathlib.Path(filename).is_absolute():
            return None
        # Resolve the target path
        target_path = (base_path / filename).resolve()
        # Ensure the file is directly inside base_dir
        if target_path.parent != base_path:
            return None
        # Ensure the resolved path is still within base_dir
        if not str(target_path).startswith(str(base_path) + os.sep):
            return None
        # Ensure it is a regular file
        if not target_path.is_file():
            return None
        # Read and return the file content
        with target_path.open('r', encoding='utf-8') as f:
            return f.read()
    except Exception:
        return None
