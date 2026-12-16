import json, os, shutil, sys, subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(ROOT, "scripts/validate_config.py")


def test_validate_config_cli_exits_zero_on_valid_repo():
    result = subprocess.run(
        [sys.executable, CLI],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert result.returncode == 0
    assert "PASS" in result.stdout


def test_validate_config_cli_reports_schedule_discrepancy():
    result = subprocess.run(
        [sys.executable, CLI],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert "Level 1" in result.stdout and "risk_money" in result.stdout.lower()


def _build_tmp_root(tmp_path):
    shutil.copytree(os.path.join(ROOT, "config"), os.path.join(tmp_path, "config"))
    return tmp_path


def _load_tmp(tmp_path, relpath):
    with open(os.path.join(tmp_path, relpath)) as f:
        return json.load(f)


def _write_tmp(tmp_path, relpath, data):
    with open(os.path.join(tmp_path, relpath), "w") as f:
        json.dump(data, f)


def _run_cli(tmp_path):
    return subprocess.run(
        [sys.executable, CLI, "--root", str(tmp_path)],
        capture_output=True, text=True, cwd=ROOT,
    )


def test_validate_config_cli_accepts_root_argument(tmp_path):
    _build_tmp_root(tmp_path)
    result = _run_cli(tmp_path)
    assert result.returncode == 0
    assert "PASS" in result.stdout


def test_validate_config_cli_fails_gracefully_on_missing_schedule_field(tmp_path):
    _build_tmp_root(tmp_path)
    schedule = _load_tmp(tmp_path, "config/challenge.schedule.observed.json")
    del schedule["levels"][4]["ending_balance"]
    _write_tmp(tmp_path, "config/challenge.schedule.observed.json", schedule)

    result = _run_cli(tmp_path)
    assert result.returncode == 1
    assert "FAIL" in result.stdout
    assert "Traceback" not in result.stderr


def test_validate_config_cli_rejects_live_trading_enabled(tmp_path):
    _build_tmp_root(tmp_path)
    strategy = _load_tmp(tmp_path, "config/strategy.baseline.json")
    strategy["strategy"]["execution"]["live_trading"] = True
    _write_tmp(tmp_path, "config/strategy.baseline.json", strategy)

    result = _run_cli(tmp_path)
    assert result.returncode == 1
    assert "live_trading" in result.stdout.lower()


def test_validate_config_cli_catches_tampered_lot_size(tmp_path):
    _build_tmp_root(tmp_path)
    schedule = _load_tmp(tmp_path, "config/challenge.schedule.observed.json")
    # ending_balance is left correct; only lot_size is tampered, so a check
    # that compares ending_balance alone would miss this.
    schedule["levels"][10]["lot_size"] = "99.99"
    _write_tmp(tmp_path, "config/challenge.schedule.observed.json", schedule)

    result = _run_cli(tmp_path)
    assert result.returncode == 1
    assert "lot_size" in result.stdout.lower()


def test_validate_config_cli_rejects_garbage_money_without_crashing(tmp_path):
    _build_tmp_root(tmp_path)
    schedule = _load_tmp(tmp_path, "config/challenge.schedule.observed.json")
    schedule["levels"][0]["starting_balance"] = "fifty dollars"
    _write_tmp(tmp_path, "config/challenge.schedule.observed.json", schedule)

    result = _run_cli(tmp_path)
    assert result.returncode == 1
    assert "FAIL" in result.stdout
    assert "Traceback" not in result.stderr


SCHEDULE = "config/challenge.schedule.observed.json"
BASELINE = "config/strategy.baseline.json"


@pytest.mark.parametrize(
    "index, field, value",
    [
        (10, "starting_balance", "1.00"),
        (4, "level", 1),
        (4, "pips", 7),
        (4, "risk_percent", "99%"),
    ],
)
def test_validate_config_cli_rejects_every_tampered_schedule_column(tmp_path, index, field, value):
    _build_tmp_root(tmp_path)
    schedule = _load_tmp(tmp_path, SCHEDULE)
    schedule["levels"][index][field] = value
    _write_tmp(tmp_path, SCHEDULE, schedule)

    result = _run_cli(tmp_path)
    assert result.returncode == 1
    assert f"{field} observed=" in result.stdout
    assert "Traceback" not in result.stderr


def _drop_execution(root):
    strategy = _load_tmp(root, BASELINE)
    del strategy["strategy"]["execution"]
    _write_tmp(root, BASELINE, strategy)


@pytest.mark.parametrize(
    "break_config",
    [
        _drop_execution,
        lambda root: (root / BASELINE).write_text("{ not json"),
        lambda root: (root / SCHEDULE).unlink(),
    ],
    ids=["missing-execution-block", "invalid-json", "missing-file"],
)
def test_validate_config_cli_reports_broken_config_without_crashing(tmp_path, break_config):
    _build_tmp_root(tmp_path)
    break_config(tmp_path)

    result = _run_cli(tmp_path)
    assert result.returncode == 1
    assert "FAIL" in result.stdout
    assert "Traceback" not in result.stderr
