import hashlib, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PINE = os.path.join(ROOT, "reference/pine/tokyo_breakout_golden_zone_v2.pine")
CHECKSUM_FILE = os.path.join(ROOT, "reference/pine/CHECKSUM.sha256")


def test_pine_file_matches_recorded_checksum():
    with open(PINE, "rb") as f:
        actual = hashlib.sha256(f.read()).hexdigest()
    with open(CHECKSUM_FILE) as f:
        recorded = f.read().split()[0].strip()
    assert actual == recorded


def test_pine_file_has_version_5_header():
    with open(PINE, encoding="utf-8") as f:
        content = f.read()
    assert "//@version=5" in content
    assert 'strategy("Tokyo Breakout + Golden Zone + RSI Div + EMA200"' in content
