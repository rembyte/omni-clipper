# tests/test_cli.py
from typer.testing import CliRunner
from omni_clipper.cli import app

runner = CliRunner()

def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage:" in result.stdout
    assert "clip" in result.stdout
    assert "init-config" in result.stdout

def test_init_config_command():
    result = runner.invoke(app, ["init-config", "--help"])
    assert result.exit_code == 0
    assert "Initialize default configuration" in result.stdout
