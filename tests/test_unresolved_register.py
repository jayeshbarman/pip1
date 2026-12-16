import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTER = os.path.join(ROOT, "docs/pine-audit/unresolved-rules.md")


def _text():
    with open(REGISTER, encoding="utf-8") as f:
        return f.read()


def test_register_covers_all_eight_known_open_items():
    text = _text()
    required_snippets = [
        "Risk interpretation", "Level 1", "11.28", "20-pip assumption",
        "Account mode", "hedging", "Trade 2 timeframe", "breakout timeframe",
        "Execution signal authority", "Live risk approval",
    ]
    missing = [s for s in required_snippets if s not in text]
    assert missing == []


def test_register_entries_have_status_field():
    text = _text()
    assert text.count("Status:") >= 8
