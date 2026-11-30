def read_config(config_dir: str, config_name: str) -> str | None:
    from pathlib import Path
    try:
        base = Path(config_dir).resolve()
        # Reject absolute config_name
        if Path(config_name).is_absolute():
            return None
        candidate = (base / config_name).resolve()
        # Ensure the resolved path stays within the base directory
        if not candidate.is_relative_to(base):
            return None
        if not candidate.is_file():
            return None
        return candidate.read_text()
    except Exception:
        return None
