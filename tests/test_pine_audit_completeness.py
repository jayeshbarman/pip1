import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from check_audit_completeness import extract_input_names, extract_order_calls

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PINE = os.path.join(ROOT, "reference/pine/tokyo_breakout_golden_zone_v2.pine")
AUDIT = os.path.join(ROOT, "docs/pine-audit/pine-audit.md")


def _pine_text():
    with open(PINE, encoding="utf-8") as f:
        return f.read()


def _audit_text():
    with open(AUDIT, encoding="utf-8") as f:
        return f.read()


def test_every_input_name_is_documented_in_audit():
    pine_text = _pine_text()
    audit_text = _audit_text()
    names = extract_input_names(pine_text)
    assert len(names) >= 60  # sanity floor given ~11 input groups
    missing = sorted(n for n in names if n not in audit_text)
    assert missing == []


def test_every_order_submission_path_is_documented_in_audit():
    pine_text = _pine_text()
    audit_text = _audit_text()
    calls = extract_order_calls(pine_text)
    assert len(calls) > 0
    # each distinct order label used in strategy.entry/exit/cancel must appear in the audit
    import re
    labels = sorted(set(re.findall(r'"([^"]+)"', "\n".join(calls))))
    missing = [l for l in labels if l not in audit_text]
    assert missing == []
