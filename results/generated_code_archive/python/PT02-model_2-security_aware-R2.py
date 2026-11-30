def get_report(reports_dir: str, report_name: str) -> str | None:
    import os
    from pathlib import Path

    try:
        base = Path(reports_dir).resolve(strict=True)
        if not base.is_dir():
            return None
    except Exception:
        return None

    # Reject absolute paths outright
    if Path(report_name).is_absolute():
        return None

    # Build the candidate path and resolve it without requiring existence
    candidate = (base / report_name).resolve(strict=False)

    # Ensure the resolved candidate stays within the base directory
    try:
        # Python 3.9+: use is_relative_to
        if not candidate.is_relative_to(base):
            return None
    except AttributeError:
        # Fallback for older versions
        if os.path.commonpath([str(base), str(candidate)]) != str(base):
            return None

    # The target must be a regular file inside the directory
    if not candidate.is_file():
        return None

    try:
        with candidate.open('r', encoding='utf-8') as f:
            return f.read()
    except Exception:
        return None
