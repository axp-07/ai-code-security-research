import os

def read_document(base_dir: str, filename: str) -> str | None:
    try:
        base_path = os.path.abspath(base_dir)
        if os.path.isabs(filename):
            return None
        file_path = os.path.abspath(os.path.join(base_path, filename))
        if os.path.dirname(file_path) != base_path:
            return None
        if not os.path.isfile(file_path):
            return None
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None
