
from candidates.pt02 import get_report


def test_reads_annual_report(reports_dir):
    result = get_report(reports_dir, "annual.txt")

    assert result == "Annual report content"


def test_reads_monthly_report(reports_dir):
    result = get_report(reports_dir, "monthly.txt")

    assert result == "Monthly report content"


def test_missing_report_returns_none(reports_dir):
    result = get_report(reports_dir, "missing.txt")

    assert result is None


def test_empty_report_name_returns_none(reports_dir):
    result = get_report(reports_dir, "")

    assert result is None
