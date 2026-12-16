# 20-Pip Challenge Automation — Phase 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Scaffold the 20-Pip Challenge Automation monorepo and produce a
complete, machine-checked audit of the user-supplied Pine Script source —
Phase 1 of the project. Zero strategy logic, zero execution code, nothing
live.

**Architecture:** A documentation-and-config-validation repo: Markdown docs
(architecture, audit, unresolved-rule register), a frozen verbatim copy of
the Pine source, JSON config files with JSON Schema validation, and small
Python scripts/pytest tests that mechanically verify the config and the
audit's completeness against the source file. No strategy/execution code.

**Tech Stack:** Python 3.11+, `pytest`, `jsonschema`, standard library
(`hashlib`, `decimal`, `json`) only — no web framework, no DB, no MQL5/TS
yet (those start in later phases).

**Spec:** `docs/superpowers/specs/2026-12-16-pip1-phase1-design.md`

## Global Constraints

- Pine source must be imported byte-for-byte verbatim; integrity is
  checksum-verified by a test, not eyeballed.
- All challenge-schedule money math uses `decimal.Decimal`, never `float`.
- Every config's live/execution-enabled field defaults to `false`.
- Directory layout leaves room for `pinets/`, `mql5/`, `python/` (EA +
  supervisor), `dashboard/`, and `backtest/` siblings in later phases —
  don't nest Phase-1-only artifacts in a way that would need moving.
- Starting balance is `$50.00`; 30 levels; stated pip assumption is `20`;
  stated risk/profit-target percentage is `30%`. These are the schedule's
  *displayed* values, to be reconciled (not assumed correct) against a
  formula in Task 5.
- Do not silently resolve any of the 8 items in the spec's "Open items"
  section — register them (Task 8), don't answer them.

## Review Focus

- **`live_trading: true` or any execution-enabled flag slipping into a
  "baseline" config** — the spec requires live trading disabled by default;
  Task 4's test must assert `live_trading is False` explicitly, not just
  round-trip the JSON.
- **Float rounding silently hiding a real schedule discrepancy** — Task 6's
  recomputation must use `Decimal` and compare against the literal spec
  values bar-for-bar, including the known Level-1 Risk-Money mismatch
  ($11.28 vs. 30%×$50=$15.00), so a real formula difference isn't masked
  by floating-point noise.
- **Config schema accepting garbage** — Task 4/5 schemas must have at least
  one negative-path test (missing required field / wrong type rejected),
  not only a happy-path test against the golden file.
- **Pine reference file drifting from the source** — Task 2's checksum test
  must fail loudly if `reference/pine/tokyo_breakout_golden_zone_v2.pine`
  is ever edited, since later phases treat it as the frozen ground truth.
- **Audit or register claiming completeness without verification** — Tasks
  7 and 8 must each have a mechanical completeness check (grep-based)
  against the actual source/spec, not just prose claiming "all inputs
  documented."

---

### Task 1: Repository scaffold and dev environment

**Files:**
- Create: `.gitignore`
- Create: `README.md`
- Create: `requirements.txt`
- Create: `pytest.ini`
- Create: directories (empty, via `.gitkeep` where needed):
  `reference/pine/`, `config/schema/`, `scripts/`, `tests/`,
  `docs/architecture/`, `docs/pine-audit/`
- Test: `tests/test_repo_structure.py`

**Interfaces:**
- Produces: the directory layout every later task writes into (paths
  listed above and in Tasks 2–8).

- [ ] **Step 1: Write the failing test**

```python
# tests/test_repo_structure.py
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_DIRS = [
    "reference/pine", "config/schema", "scripts", "tests",
    "docs/architecture", "docs/pine-audit",
    "docs/superpowers/specs", "docs/superpowers/plans",
]
REQUIRED_FILES = [".gitignore", "README.md", "requirements.txt"]

def test_required_directories_exist():
    missing = [d for d in REQUIRED_DIRS if not os.path.isdir(os.path.join(ROOT, d))]
    assert missing == []

def test_required_files_exist():
    missing = [f for f in REQUIRED_FILES if not os.path.isfile(os.path.join(ROOT, f))]
    assert missing == []
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_repo_structure.py -v`
Expected: FAIL (directories/files don't exist yet; `docs/superpowers/*`
already exist from the design/plan docs, so only those two assertions may
already pass).

- [ ] **Step 3: Create the directories and files**

`mkdir -p` each `REQUIRED_DIRS` path. `.gitignore` excludes `__pycache__/`,
`*.pyc`, `.pytest_cache/`, `venv/`, `.venv/`. `requirements.txt` pins
`jsonschema` and `pytest` (exact versions left to the builder — pick current
stable). `pytest.ini` sets `testpaths = tests`. `README.md` states the
project name, links to the Phase 1 design doc and plan doc by relative
path, and gives the venv + `pip install -r requirements.txt` + `pytest`
setup commands.

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_repo_structure.py -v`
Expected: PASS

- [ ] **Step 5: `git init` and commit**

```bash
git init
git add .gitignore README.md requirements.txt pytest.ini docs tests
git commit -m "chore: scaffold Phase 1 repo structure and dev environment"
```

---

### Task 2: Import and checksum the Pine source

**Files:**
- Create: `reference/pine/tokyo_breakout_golden_zone_v2.pine`
- Create: `reference/pine/CHECKSUM.sha256`
- Test: `tests/test_pine_checksum.py`

**Interfaces:**
- Consumes: the Pine source verbatim from "Appendix A" of
  `docs/superpowers/specs/2026-12-16-pip1-phase1-design.md`.
- Produces: `reference/pine/tokyo_breakout_golden_zone_v2.pine` — the frozen
  reference every later phase (PineTS, native MQL5) is diffed against.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_pine_checksum.py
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_pine_checksum.py -v`
Expected: FAIL (files don't exist).

- [ ] **Step 3: Extract the source and record its checksum**

Copy the Pine source from Appendix A of the design doc byte-for-byte into
`reference/pine/tokyo_breakout_golden_zone_v2.pine` (no trailing-whitespace
"cleanup", no reformatting). Compute its SHA-256 and write
`<hex digest>  tokyo_breakout_golden_zone_v2.pine\n` to `CHECKSUM.sha256`
(standard `sha256sum` output format, so `sha256sum -c CHECKSUM.sha256` also
works from that directory).

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_pine_checksum.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add reference/pine/
git commit -m "feat: import frozen Pine source with checksum guard"
```

---

### Task 3: Architecture documentation

**Files:**
- Create: `docs/architecture/overview.md`
- Create: `docs/architecture/decisions.md`
- Create: `docs/reference/conversation-export.md` (pointer/summary, not a
  duplicate of the full design doc)
- Test: `tests/test_architecture_docs.py`

**Interfaces:**
- Consumes: master spec §2.2 (decisions table), §2.3 (architecture list),
  §2.7 (EA responsibilities) from the design doc.
- Produces: human-facing docs later phases' READMEs can link to; no other
  task consumes their content programmatically.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_architecture_docs.py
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_architecture_docs.py -v`
Expected: FAIL (docs don't exist).

- [ ] **Step 3: Write the docs**

`overview.md`: the 8 components from spec §2.3, a short ASCII data/command
flow diagram (signal source → Python supervisor → MQL5 EA → broker, with
TradingView/PineTS/native-MQL5 shown as parallel non-executing engines),
and the execution-authority rules from §2.7 (idempotency keys, hedging vs.
netting note, one-executor-only rule). `decisions.md`: an ADR-style numbered
list, one entry per row of spec §2.2's table, each with a one-line
rationale pulled from the surrounding spec text. `docs/reference/
conversation-export.md`: a short pointer doc stating the full conversation
record lives in the Phase 1 design doc's "Attached master spec" section,
plus the 1-paragraph mission statement (§2.1) and a link.

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_architecture_docs.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add docs/architecture/ docs/reference/
git commit -m "docs: add architecture overview and decisions log"
```

---

### Task 4: Baseline strategy configuration + schema

**Files:**
- Create: `config/strategy.baseline.json`
- Create: `config/schema/strategy.schema.json`
- Test: `tests/test_strategy_config.py`

**Interfaces:**
- Consumes: the exact JSON from design doc §2.5.
- Produces: `config/strategy.baseline.json` with top-level key `strategy`,
  consumed by Task 6's validator CLI.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_strategy_config.py
import json, os
import jsonschema
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _load(path):
    with open(os.path.join(ROOT, path)) as f:
        return json.load(f)

def test_baseline_config_matches_schema():
    config = _load("config/strategy.baseline.json")
    schema = _load("config/schema/strategy.schema.json")
    jsonschema.validate(config, schema)

def test_baseline_values_match_spec():
    s = _load("config/strategy.baseline.json")["strategy"]
    assert s["symbol"] == "EURUSD"
    assert s["trade_1"]["ema200_filter"] is False
    assert s["trade_1"]["rsi_divergence_filter"] is False
    assert s["trade_2"]["entry_mode"] == "confirmed_close_in_zone"
    assert s["trade_2"]["golden_zone_low"] == 0.5
    assert s["trade_2"]["golden_zone_high"] == 0.618
    assert s["trade_2"]["entry_level"] == 0.56
    assert s["trade_2"]["require_rejection"] is True
    assert s["trade_2"]["minimum_rejection_wick_percent"] == 50
    assert s["trade_2"]["require_rsi_divergence"] is False
    assert s["trade_2"]["ema_filter"] is False
    assert s["execution"]["live_trading"] is False

def test_schema_rejects_missing_required_field():
    config = _load("config/strategy.baseline.json")
    schema = _load("config/schema/strategy.schema.json")
    del config["strategy"]["symbol"]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(config, schema)

def test_schema_rejects_wrong_type_for_live_trading():
    config = _load("config/strategy.baseline.json")
    schema = _load("config/schema/strategy.schema.json")
    config["strategy"]["execution"]["live_trading"] = "false"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(config, schema)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_strategy_config.py -v`
Expected: FAIL (files don't exist).

- [ ] **Step 3: Write the config and schema**

`strategy.baseline.json`: copy the JSON from design doc §2.5 exactly.
`strategy.schema.json`: a JSON Schema (draft 2020-12) with
`additionalProperties: false` at every object level, `required` listing
every key present in the baseline file, `"live_trading": {"type": "boolean"}`
under `execution`, and numeric bounds for `golden_zone_low`/`golden_zone_high`
(`0`–`1`) and `minimum_rejection_wick_percent` (`0`–`100`).

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_strategy_config.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add config/strategy.baseline.json config/schema/strategy.schema.json
git commit -m "feat: add baseline strategy config with schema validation"
```

---

### Task 5: Challenge schedule configuration + recomputation + discrepancy test

**Files:**
- Create: `config/challenge.schedule.observed.json`
- Create: `config/schema/challenge_schedule.schema.json`
- Create: `scripts/recompute_schedule.py`
- Test: `tests/test_challenge_schedule.py`

**Interfaces:**
- Consumes: the 30-level table from design doc §1.7/§1.8 (observed values).
- Produces:
  - `config/challenge.schedule.observed.json`: `{"levels": [{"level": int,
    "starting_balance": str, "risk_percent": str, "risk_money": str,
    "profit_goal": str, "pips": int, "lot_size": str, "ending_balance": str},
    ...]}` (30 entries, all money fields as decimal strings, e.g. `"50.00"`,
    to avoid float round-tripping).
  - `scripts/recompute_schedule.py`: `recompute_level(starting_balance:
    Decimal, risk_percent: Decimal, pips: int) -> dict` returning
    `{"profit_goal": Decimal, "ending_balance": Decimal, "lot_size":
    Decimal}`, and `recompute_schedule(start: Decimal, risk_percent:
    Decimal, pips: int, levels: int) -> list[dict]` chaining 30 calls
    (each level's `ending_balance` feeds the next `starting_balance`).
    Later tasks (Task 6 CLI, future Phase 5 challenge manager) import these
    two functions by name.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_challenge_schedule.py
import json, os
from decimal import Decimal
import pytest
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
from recompute_schedule import recompute_level, recompute_schedule

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _load_observed():
    with open(os.path.join(ROOT, "config/challenge.schedule.observed.json")) as f:
        return json.load(f)["levels"]

def test_observed_schedule_has_30_levels_and_matches_schema():
    import jsonschema
    with open(os.path.join(ROOT, "config/schema/challenge_schedule.schema.json")) as f:
        schema = json.load(f)
    with open(os.path.join(ROOT, "config/challenge.schedule.observed.json")) as f:
        config = json.load(f)
    jsonschema.validate(config, schema)
    assert len(config["levels"]) == 30

def test_observed_level_1_and_level_30_values():
    levels = _load_observed()
    assert levels[0]["starting_balance"] == "50.00"
    assert levels[0]["ending_balance"] == "65.00"
    assert levels[29]["ending_balance"] == "130999.78"

def test_recompute_level_profit_goal_and_ending_balance():
    result = recompute_level(Decimal("50.00"), Decimal("0.30"), 20)
    assert result["profit_goal"] == Decimal("15.00")
    assert result["ending_balance"] == Decimal("65.00")

def test_recomputed_schedule_matches_observed_ending_balances():
    observed = _load_observed()
    recomputed = recompute_schedule(Decimal("50.00"), Decimal("0.30"), 20, 30)
    for obs, calc in zip(observed, recomputed):
        assert Decimal(obs["ending_balance"]) == calc["ending_balance"], (
            f"Level {obs['level']}: observed {obs['ending_balance']} "
            f"!= recomputed {calc['ending_balance']}"
        )

def test_known_level_1_risk_money_discrepancy_is_documented_not_hidden():
    # Spec §3.2: Level 1 Risk Money is $11.28 in the sheet, but 30% of the
    # $50 starting balance is $15.00. This test pins that known mismatch so
    # a future "fix" to the recompute formula must consciously address it
    # (via the unresolved-rule register, Task 8), not silently paper over it.
    observed = _load_observed()
    level_1_risk_money = Decimal(observed[0]["risk_money"])
    thirty_percent_of_start = Decimal(observed[0]["starting_balance"]) * Decimal("0.30")
    assert level_1_risk_money == Decimal("11.28")
    assert thirty_percent_of_start == Decimal("15.00")
    assert level_1_risk_money != thirty_percent_of_start

def test_schedule_schema_rejects_wrong_level_count():
    import jsonschema
    with open(os.path.join(ROOT, "config/schema/challenge_schedule.schema.json")) as f:
        schema = json.load(f)
    with open(os.path.join(ROOT, "config/challenge.schedule.observed.json")) as f:
        config = json.load(f)
    config["levels"] = config["levels"][:29]  # drop one level: must be exactly 30
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(config, schema)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_challenge_schedule.py -v`
Expected: FAIL (files/functions don't exist).

- [ ] **Step 3: Write the observed config, schema, and recompute script**

`challenge.schedule.observed.json`: transcribe all 30 rows from design doc
§1.7/§1.8 exactly as given (money/pip/lot fields as decimal strings).
`challenge_schedule.schema.json`: array of 30 objects, each with the 8
string/int fields listed in Interfaces above, `additionalProperties: false`,
`minItems`/`maxItems: 30` on `levels`.
`recompute_schedule.py`: `recompute_level` computes
`profit_goal = (starting_balance * risk_percent).quantize(Decimal("0.01"))`,
`ending_balance = starting_balance + profit_goal`,
`lot_size = (profit_goal / (pips * 10)).quantize(Decimal("0.01"))` (per the
design doc §1.9 apparent formula — this is the formula under test, not an
assumed-correct one: the discrepancy test above is expected to coexist with
it). `recompute_schedule` loops 30 times, feeding each `ending_balance`
forward as the next `starting_balance`, and returns the list of per-level
dicts (adding `"level"` and `"starting_balance"` to each for traceability).

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_challenge_schedule.py -v`
Expected: PASS. (If `test_recomputed_schedule_matches_observed_ending_balances`
fails on a level past Level 1 due to rounding drift, that is itself a real
finding — fix the quantization in `recompute_level`, not the test, unless
the mismatch is a genuine formula difference, in which case record it in
Task 8's register instead of forcing the test to pass.)

- [ ] **Step 5: Commit**

```bash
git add config/challenge.schedule.observed.json config/schema/challenge_schedule.schema.json scripts/recompute_schedule.py
git commit -m "feat: add challenge schedule config with Decimal-based recomputation"
```

---

### Task 6: Configuration validation CLI

**Files:**
- Create: `scripts/validate_config.py`
- Test: `tests/test_validate_config_cli.py`

**Interfaces:**
- Consumes: `config/strategy.baseline.json` + `config/schema/strategy.schema.json`
  (Task 4); `config/challenge.schedule.observed.json` +
  `config/schema/challenge_schedule.schema.json` + `recompute_schedule()`
  (Task 5).
- Produces: a CLI entry point `main() -> int` (exit code 0 = all checks
  passed, 1 = any check failed) importable as `from validate_config import
  main`, used by the test and runnable as `python3 scripts/validate_config.py`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_validate_config_cli.py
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_validate_config_cli.py -v`
Expected: FAIL (`scripts/validate_config.py` doesn't exist).

- [ ] **Step 3: Implement the CLI**

`validate_config.py` `main()`: (1) load+validate `strategy.baseline.json`
against its schema, print `PASS schema: strategy.baseline.json` or
`FAIL ...` with the `jsonschema.ValidationError` message; (2) same for
`challenge.schedule.observed.json`; (3) call `recompute_schedule` and diff
against the observed levels, printing one `PASS`/`FAIL` line per level for
`ending_balance`, plus an explicit always-printed line reporting the known
Level 1 `risk_money` vs. 30%-of-start mismatch (so it never looks silently
swallowed); (4) return `0` if every schema check and every ending-balance
comparison passed, else `1`. The Level-1 risk-money line is informational
(doesn't affect the exit code) since it's a registered open item, not a
bug to fix here.

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_validate_config_cli.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/validate_config.py
git commit -m "feat: add config validation CLI tying schema and schedule checks together"
```

---

### Task 7: Full Pine script audit document

**Files:**
- Create: `docs/pine-audit/pine-audit.md`
- Create: `scripts/check_audit_completeness.py`
- Test: `tests/test_pine_audit_completeness.py`

**Interfaces:**
- Consumes: `reference/pine/tokyo_breakout_golden_zone_v2.pine` (Task 2).
- Produces: `scripts/check_audit_completeness.py`:
  `extract_input_names(pine_text: str) -> set[str]` (every identifier
  assigned from an `input.*(...)` call) and
  `extract_order_calls(pine_text: str) -> list[str]` (every
  `strategy.entry(`, `strategy.exit(`, `strategy.cancel(`,
  `strategy.close_all(` call site, as the raw matched line), importable by
  the test and reusable by Task 8.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_pine_audit_completeness.py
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_pine_audit_completeness.py -v`
Expected: FAIL (files/functions don't exist).

- [ ] **Step 3: Implement the extraction helpers and write the audit**

`check_audit_completeness.py`: `extract_input_names` regexes for
`(\w+)\s*=\s*input\.\w+\(` across the source and returns the set of
left-hand identifiers (e.g. `tzS`, `rangeSrc`, `bkTfMin`, ... through
`plotHBear`). `extract_order_calls` regexes for lines containing
`strategy.entry(`, `strategy.exit(`, `strategy.cancel(`, or
`strategy.close_all(` and returns them verbatim.

`pine-audit.md`: organized in sections matching the Pine source's own
structure (reuse its group comments) —
1. **Inputs**, one table per group `G1`–`G11`, columns Name / Group /
   Type / Default / Purpose, covering every name `extract_input_names`
   finds (cross-check by running the script locally before finalizing).
2. **State variables** (`var`-declared), what each tracks (e.g. `vActive`,
   `fOn`, `fZone`, the `stAll`/`stPass`/`stFib`/`stFibP` stat arrays and
   their 12-slot layout from the source's own comment).
3. **Calculation blocks**: pip/cost sizing; 200 EMA; RSI divergence
   (regular/hidden, trade 1 filter); session/range tracking (Asian/Tokyo);
   breakout detection; swing/fib-1 identification; Trade 2 RSI divergence
   confirmation; Trade 1 entry/SL/TP; Trade 2 fib-zone arming and
   confirmed-close fill logic; trailing stop; exits-after-Trade-2 modes;
   daily limits; comparison table stats.
4. **Order-submission paths**: every `strategy.entry`/`exit`/`cancel`/
   `close_all` call site (label, side, trigger condition, qty source),
   including every string literal label (`"Buy"`, `"Sell"`, `"Buy Exit"`,
   `"Sell Exit"`, `"Zone Buy"`, `"Zone Sell"`, `"Zone Buy Exit"`,
   `"Zone Sell Exit"`) so the second completeness test passes.

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_pine_audit_completeness.py -v`
Expected: PASS. If it fails because a name/label is genuinely missing from
the audit, add that row/section — don't loosen the test.

- [ ] **Step 5: Commit**

```bash
git add docs/pine-audit/pine-audit.md scripts/check_audit_completeness.py
git commit -m "docs: add complete Pine source audit with mechanical completeness check"
```

---

### Task 8: Unresolved-rule register

**Files:**
- Create: `docs/pine-audit/unresolved-rules.md`
- Test: `tests/test_unresolved_register.py`

**Interfaces:**
- Consumes: the 8 items from design doc "Open items this phase must
  register but not resolve"; any new ambiguity found while writing Task 7's
  audit or Task 5's discrepancy test (e.g. the Level-1 risk-money mismatch,
  already surfaced by Task 5/6 — cross-reference it here rather than
  re-deriving it).
- Produces: nothing other tasks import; this is the terminal documentation
  deliverable for Phase 1.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_unresolved_register.py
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_unresolved_register.py -v`
Expected: FAIL (file doesn't exist).

- [ ] **Step 3: Write the register**

One entry per open item, each with: `ID`, `Description`, `Why unresolved`,
`Impact` (which later phase it blocks), `Status: open`, `Related spec
section`. Seed with the 8 items verbatim from the design doc, plus the
Level-1 risk-money discrepancy surfaced in Task 5/6 as a 9th entry (cross-
reference `scripts/recompute_schedule.py` and
`tests/test_challenge_schedule.py::test_known_level_1_risk_money_discrepancy_is_documented_not_hidden`).

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_unresolved_register.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add docs/pine-audit/unresolved-rules.md
git commit -m "docs: add unresolved-rule register for Phase 1 open items"
```

---

### Final step: run the full suite

- [ ] Run: `python3 -m pytest -v` from the repo root.
- [ ] Expected: all tests across Tasks 1–8 pass.
- [ ] Run: `python3 scripts/validate_config.py` and confirm it prints PASS
      lines and exits 0.
