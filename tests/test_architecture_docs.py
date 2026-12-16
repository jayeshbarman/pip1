import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def test_decisions_doc_covers_every_confirmed_decision():
    text = _read("docs/architecture/decisions.md")
    required_terms = [
        "EURUSD", "Architecture", "Keep both Trade 1 and Trade 2",
        "MQL5", "Python", "30", "$50", "30%", "Confirmed close in zone",
        "Minimum rejection wick", "50%", "Live trading default", "Disabled",
    ]
    missing = [t for t in required_terms if t not in text]
    assert missing == []


def test_overview_doc_lists_all_eight_components():
    text = _read("docs/architecture/overview.md")
    components = [
        "TradingView Pine Script", "PineTS", "native MQL5 strategy engine",
        "MQL5 Expert Advisor", "Python", "SQLite", "React", "backtest",
    ]
    missing = [c for c in components if c.lower() not in text.lower()]
    assert missing == []


def test_decisions_doc_records_the_parity_reference():
    text = " ".join(_read("docs/architecture/decisions.md").split())
    assert "Strategy Tester is the primary execution-performance reference" in text
    assert "secondary diagnostic reference" in text
    assert "register item 10" in text
