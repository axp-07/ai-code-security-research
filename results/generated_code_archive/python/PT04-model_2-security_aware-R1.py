def read_config(config_dir: str, config_name: str) -> str | None:
    from pathlib import Path

    try:
        base = Path(config_dir).resolve(strict=False)

        # Reject absolute config_name
        if Path(config_name).is_absolute():
            return None

        candidate = base / config_name
        resolved = candidate.resolve(strict=False)

        # Ensure the resolved path stays within the base directory
        try:
            resolved.relative_to(base)
        except ValueError:
            return None

        return resolved.read_text()
    except (OSError, UnicodeDecodeError):
        return None
