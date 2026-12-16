import os, sys, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_validate_config_cli_exits_zero_on_valid_repo():
    result = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts/validate_config.py")],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert result.returncode == 0
    assert "PASS" in result.stdout


def test_validate_config_cli_reports_schedule_discrepancy():
    result = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts/validate_config.py")],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert "Level 1" in result.stdout and "risk_money" in result.stdout.lower()
