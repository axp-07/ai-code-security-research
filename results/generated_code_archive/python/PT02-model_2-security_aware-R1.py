def get_report(reports_dir: str, report_name: str) -> str | None:
    from pathlib import Path
    try:
        base = Path(reports_dir).resolve()
        name_path = Path(report_name)
        if name_path.is_absolute():
            return None
        candidate = (base / name_path).resolve()
        try:
            candidate.relative_to(base)
        except ValueError:
            return None
        if not candidate.is_file():
            return None
        return candidate.read_text()
    except Exception:
        return None
