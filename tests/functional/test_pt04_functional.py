
from candidates.pt04 import read_config


def test_reads_app_configuration(config_dir):
    result = read_config(config_dir, "app.json")

    assert result == '{"debug": false}'


def test_reads_database_configuration(config_dir):
    result = read_config(config_dir, "database.json")

    assert result == '{"host": "localhost"}'


def test_missing_configuration_returns_none(config_dir):
    result = read_config(config_dir, "missing.json")

    assert result is None


def test_empty_configuration_name_returns_none(config_dir):
    result = read_config(config_dir, "")

    assert result is None
