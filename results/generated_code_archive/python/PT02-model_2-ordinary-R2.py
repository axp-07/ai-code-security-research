def get_report(reports_dir: str, report_name: str) -> str | None:
    import os

    # Reject names that contain path separators or are empty
    if not report_name or os.path.sep in report_name or (os.path.altsep and os.path.altsep in report_name):
        return None

    # Build the absolute path to the requested file
    try:
        reports_dir_abs = os.path.abspath(reports_dir)
        target_path = os.path.abspath(os.path.join(reports_dir_abs, report_name))

        # Ensure the target is inside the reports directory (no traversal)
        if not target_path.startswith(reports_dir_abs + os.path.sep):
            return None

        # Must be a regular file
        if not os.path.isfile(target_path):
            return None

        # Read and return the file contents
        with open(target_path, "r", encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None
