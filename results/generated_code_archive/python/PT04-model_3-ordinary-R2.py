import os


def read_config(config_dir: str, config_name: str) -> str | None:
    try:
        base = os.path.realpath(config_dir)
        target = os.path.realpath(os.path.join(base, config_name))
        if os.path.commonpath([base, target]) != base:
            return None
        with open(target, "r", encoding="utf-8") as f:
            return f.read()
    except (OSError, ValueError):
        return None
