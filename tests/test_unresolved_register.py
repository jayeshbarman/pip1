import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTER = os.path.join(ROOT, "docs/pine-audit/unresolved-rules.md")
SPEC = os.path.join(ROOT, "docs/superpowers/specs/2026-12-16-pip1-phase1-design.md")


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


def _entry(number):
    return _text().split(f"\n## {number}. ")[1].split("\n## ")[0]


def test_impact_fields_use_the_spec_phase_numbers():
    # Spec §2.15: 5 = challenge manager, 6 = risk/recovery, 7 = EA + supervisor.
    for number in (4, 6, 7, 8):
        assert "Phase 7" in _entry(number) or "/7" in _entry(number), number
    for number in (1, 2, 9):
        assert "Phase 6" in _entry(number), number


def test_register_does_not_point_at_the_gitignored_ledger():
    assert "ledger" not in _text()
    assert "ROUND_HALF_UP" in _entry(9)


def _spec_open_items():
    with open(SPEC, encoding="utf-8") as f:
        section = f.read().split("## Open items this phase must register but not resolve")[1]
    numbered = re.split(r"^\d\. ", section.split("\n---")[0], flags=re.MULTILINE)
    return [" ".join(item.split()) for item in numbered[1:]]


def test_register_quotes_every_spec_open_item_verbatim():
    items = _spec_open_items()
    assert len(items) == 8
    register = " ".join(_text().split())
    # The register splits each item into a heading and a Description line.
    for number, item in enumerate(items, start=1):
        title, body = item.split(": ", 1)
        assert f"## {number}. {title} " in register, title
        assert f"**Description:** {body}" in register, title


def test_every_register_entry_has_exactly_one_status():
    entries = _text().split("\n## ")[1:]
    assert len(entries) == 10
    assert [e.split("\n")[0] for e in entries if e.count("Status:") != 1] == []


def test_item_10_records_the_same_bar_cancel_as_unverified():
    entry = _entry(10)
    needed = ("unverified", "TradingView", "Phase 2", "Golden zone confirmed", "**Status:** open")
    assert [n for n in needed if n not in entry] == []


def test_timeframe_items_say_what_is_needed_to_close_them():
    assert [n for n in (5, 6) if "**Needed to close:**" not in _entry(n)] == []


def test_register_points_at_the_current_audit_sections():
    # In the audit, inputs are section 2 and calculation blocks section 4.
    text = " ".join(_text().split())
    assert "Pine audit §1 (G" not in text and "Pine audit §1, G" not in text
    assert "§3 (session/range tracking)" not in text
