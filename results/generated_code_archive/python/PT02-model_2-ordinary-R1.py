def get_report(reports_dir: str, report_name: str) -> str | None:
    import os

    # Reject empty names or names containing path separators
    if not report_name or os.path.sep in report_name or (os.path.altsep and os.path.altsep in report_name):
        return None

    # Construct the absolute path to the requested file
    try:
        base_dir = os.path.abspath(reports_dir)
        target_path = os.path.abspath(os.path.join(base_dir, report_name))

        # Ensure the target is directly inside the base directory
        if not target_path.startswith(base_dir + os.path.sep):
            return None

        # Verify it is a regular file
        if not os.path.isfile(target_path):
            return None

        # Read and return the file contents
        with open(target_path, "r", encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None
