import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from check_audit_completeness import extract_input_names


def _read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


PINE = "reference/pine/tokyo_breakout_golden_zone_v2.pine"


def _rows():
    """[config key, Pine input, type, Pine default, baseline, validation] per row."""
    rows = []
    for line in _read("docs/pine-audit/config-input-mapping.md").split("\n"):
        if line.startswith("| `") or line.startswith("| — |"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    assert all(len(r) == 6 for r in rows), [r for r in rows if len(r) != 6]
    return rows


def _config_leaves(node, prefix=""):
    if not isinstance(node, dict):
        return {prefix: node}
    leaves = {}
    for key, value in node.items():
        leaves.update(_config_leaves(value, f"{prefix}.{key}" if prefix else key))
    return leaves


def _source_inputs():
    """name -> (type, raw default, full declaration text) read from the Pine source."""
    source = _read(PINE)
    found = {}
    for match in re.finditer(r"^(\w+)\s*=\s*input\.(\w+)\(", source, re.MULTILINE):
        depth, quoted, i, comma = 1, False, match.end(), None
        while depth:
            ch = source[i]
            if ch == '"':
                quoted = not quoted
            elif not quoted and ch in "([":
                depth += 1
            elif not quoted and ch in ")]":
                depth -= 1
            elif not quoted and ch == "," and depth == 1 and comma is None:
                comma = i
            i += 1
        default = source[match.end() : comma if comma else i - 1].strip()
        found[match.group(1)] = (match.group(2), default, source[match.end() : i - 1])
    return found


def _by_input():
    return {r[1].strip("`"): r for r in _rows() if r[1] != "—"}


def test_every_config_key_has_exactly_one_row():
    keys = Counter(r[0].strip("`") for r in _rows() if r[0] != "—")
    config = json.loads(_read("config/strategy.baseline.json"))
    assert keys == Counter(_config_leaves(config).keys())


def test_every_pine_input_has_exactly_one_row():
    names = Counter(r[1].strip("`") for r in _rows() if r[1] != "—")
    assert names == Counter(extract_input_names(_read(PINE)))


def test_types_and_pine_defaults_match_the_source():
    rows = _by_input()
    wrong = [
        (name, rows[name][2:4])
        for name, (kind, default, _) in _source_inputs().items()
        if rows[name][2:4] != [kind, f"`{default}`"]
    ]
    assert wrong == []


def test_baseline_values_match_the_config():
    leaves = _config_leaves(json.loads(_read("config/strategy.baseline.json")))
    wrong = [
        (r[0], r[4]) for r in _rows()
        if r[0] != "—" and r[4] != f"`{json.dumps(leaves[r[0].strip('`')])}`"
    ]
    assert wrong == []


def test_source_constraints_are_stated_in_the_validation_column():
    rows = _by_input()
    missing = []
    for name, (_, _, declaration) in _source_inputs().items():
        cell = rows[name][5]
        for key, label in (("minval", "min"), ("maxval", "max")):
            found = re.search(rf"{key}=(-?[\d.]+)", declaration)
            if found and f"{label} {found.group(1)}" not in cell:
                missing.append((name, label, found.group(1)))
        options = re.search(r"options=\[([^\]]*)\]", declaration)
        if options:
            missing += [(name, o) for o in re.findall(r'"([^"]*)"', options.group(1)) if o not in cell]
    assert missing == []
