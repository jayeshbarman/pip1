import argparse
import json
import os
import sys
from decimal import Decimal, InvalidOperation

import jsonschema

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recompute_schedule import recompute_schedule

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Spec §2.9: the challenge schedule's reference lot-size column assumes a
# flat 20-pip move per level; it is not derived from the strategy config.
SCHEDULE_PIPS_ASSUMPTION = 20
SCHEDULE_RISK_PERCENT = "30%"
SCHEDULE_MONEY_FIELDS = ("starting_balance", "profit_goal", "lot_size", "ending_balance")


def _load(root, path):
    with open(os.path.join(root, path)) as f:
        return json.load(f)


def _check_schema(root, config_path, schema_path):
    config = _load(root, config_path)
    schema = _load(root, schema_path)
    try:
        jsonschema.validate(config, schema)
        print(f"PASS schema: {config_path}")
        return True
    except jsonschema.ValidationError as exc:
        print(f"FAIL schema: {config_path}: {exc.message}")
        return False


def _check_live_trading_disabled(root):
    strategy = _load(root, "config/strategy.baseline.json")["strategy"]
    if strategy["execution"]["live_trading"] is False:
        print("PASS live_trading: disabled")
        return True
    print("FAIL live_trading: must be false in config/strategy.baseline.json")
    return False


def _check_schedule(root, schedule_schema_ok):
    if not schedule_schema_ok:
        print("FAIL schedule: skipped (schedule failed schema validation above)")
        return False

    observed = _load(root, "config/challenge.schedule.observed.json")["levels"]
    recomputed = recompute_schedule(
        Decimal(observed[0]["starting_balance"]),
        Decimal("0.30"),
        SCHEDULE_PIPS_ASSUMPTION,
        len(observed),
    )
    if len(observed) != len(recomputed):
        print(
            f"FAIL schedule: observed has {len(observed)} levels, "
            f"recomputed has {len(recomputed)}"
        )
        return False

    all_passed = True
    for position, (obs, calc) in enumerate(zip(observed, recomputed), start=1):
        try:
            expected = {
                "level": position,
                "pips": SCHEDULE_PIPS_ASSUMPTION,
                "risk_percent": SCHEDULE_RISK_PERCENT,
            }
            expected.update({f: calc[f] for f in SCHEDULE_MONEY_FIELDS})
            fields_ok = True
            for field, want in expected.items():
                got = Decimal(obs[field]) if field in SCHEDULE_MONEY_FIELDS else obs[field]
                if got != want:
                    print(
                        f"FAIL schedule level {position}: {field} "
                        f"observed={got} expected={want}"
                    )
                    fields_ok = False
            if fields_ok:
                print(
                    f"PASS schedule level {position}: ending_balance "
                    f"{Decimal(obs['ending_balance'])}"
                )
            else:
                all_passed = False
        except (KeyError, InvalidOperation) as exc:
            print(f"FAIL schedule level {position}: {exc}")
            all_passed = False

    try:
        level_1_risk_money = Decimal(observed[0]["risk_money"])
        thirty_percent_of_start = Decimal(observed[0]["starting_balance"]) * Decimal("0.30")
        print(
            "INFO Level 1 risk_money is "
            f"{level_1_risk_money} but 30% of starting_balance is "
            f"{thirty_percent_of_start} — known, registered discrepancy "
            "(see docs/pine-audit/unresolved-rules.md); does not fail validation."
        )
    except (KeyError, InvalidOperation):
        pass

    return all_passed


def _guard(name, check, *args):
    """Run one check; a missing or malformed file is a FAIL line, not a traceback."""
    try:
        return check(*args)
    except (OSError, ValueError, LookupError, TypeError, ArithmeticError) as exc:
        print(f"FAIL {name}: {type(exc).__name__}: {exc}")
        return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=DEFAULT_ROOT)
    args = parser.parse_args(argv)
    root = args.root

    strategy_schema_ok = _guard(
        "schema: config/strategy.baseline.json",
        _check_schema,
        root,
        "config/strategy.baseline.json",
        "config/schema/strategy.schema.json",
    )
    schedule_schema_ok = _guard(
        "schema: config/challenge.schedule.observed.json",
        _check_schema,
        root,
        "config/challenge.schedule.observed.json",
        "config/schema/challenge_schedule.schema.json",
    )
    live_trading_ok = _guard("live_trading", _check_live_trading_disabled, root)
    schedule_ok = _guard("schedule", _check_schedule, root, schedule_schema_ok)

    return 0 if all([strategy_schema_ok, schedule_schema_ok, live_trading_ok, schedule_ok]) else 1


if __name__ == "__main__":
    sys.exit(main())
