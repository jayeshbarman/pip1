# 20-Pip Challenge Automation

Automates a EURUSD "Tokyo Breakout + Golden Zone + RSI Div + EMA200"
trading strategy to progress through a 30-level, $50-starting compounding
challenge. See the project documents below for full context before
touching any code here.

- **Design spec (Phase 1):** [`docs/superpowers/specs/2026-12-16-pip1-phase1-design.md`](docs/superpowers/specs/2026-12-16-pip1-phase1-design.md)
- **Implementation plan (Phase 1):** [`docs/superpowers/plans/2026-12-16-pip1-phase1-plan.md`](docs/superpowers/plans/2026-12-16-pip1-phase1-plan.md)
- **Architecture overview:** [`docs/architecture/overview.md`](docs/architecture/overview.md)
- **Confirmed decisions:** [`docs/architecture/decisions.md`](docs/architecture/decisions.md)
- **Pine source audit:** [`docs/pine-audit/pine-audit.md`](docs/pine-audit/pine-audit.md)
- **Unresolved-rule register:** [`docs/pine-audit/unresolved-rules.md`](docs/pine-audit/unresolved-rules.md)

Phase 1 only: repository scaffold, a frozen verbatim copy of the
user-supplied Pine strategy, config validation, and the audit above.
**No strategy logic, no execution code, and nothing live yet.**

## Dev setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
```

## Config validation

```bash
.venv/bin/python scripts/validate_config.py
```
