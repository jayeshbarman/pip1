import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from check_audit_completeness import extract_input_names, extract_order_calls, extract_var_names, missing_order_rows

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


def test_every_var_name_is_documented_in_audit():
    pine_text = _pine_text()
    audit_text = _audit_text()
    names = extract_var_names(pine_text)
    assert len(names) >= 60  # sanity floor given the state-variable groups
    missing = sorted(n for n in names if n not in audit_text)
    assert missing == []


def test_arming_rule_description_matches_the_source_direction():
    # I1 (review finding): the audit previously said the zone order arms
    # "once price has reversed into profitable territory relative to
    # Trade 1" — backwards. pine:802 arms it on the LOSING side
    # (fDir * (zEntry - vEntry) < 0); the reversal only FILLS it later.
    audit_text = _audit_text()
    assert "reversed into profitable territory" not in audit_text
    assert "losing side" in audit_text


def test_audit_documents_strategy_declaration_and_trade_resolution():
    # I2 (review finding): the audit omitted the strategy() declaration
    # flags and the open-trade resolution block that later phases need
    # to reproduce (pyramiding, process_orders_on_close, the SL-wins-ties
    # rule in f_exit, and the runtime.error input guards).
    audit_text = _audit_text()
    for snippet in (
        "process_orders_on_close", "pyramiding", "runtime.error", "f_exit",
    ):
        assert snippet in audit_text, f"missing: {snippet}"


def test_every_order_call_site_has_its_own_audit_row():
    # A label check alone passes if one of several call sites sharing a label
    # (e.g. the line 862 "Buy Exit" re-issue) is dropped from the table.
    pine_text = _pine_text()
    audit_text = _audit_text()
    assert missing_order_rows(pine_text, audit_text) == []
    without_862 = "\n".join(
        line for line in audit_text.split("\n") if not line.startswith("| 862 |")
    )
    assert missing_order_rows(pine_text, without_862) == [862]
