import json
import os
import sys
from decimal import Decimal

import jsonschema

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recompute_schedule import recompute_schedule

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Spec §2.9: the challenge schedule's reference lot-size column assumes a
# flat 20-pip move per level; it is not derived from the strategy config.
SCHEDULE_PIPS_ASSUMPTION = 20


def _load(path):
    with open(os.path.join(ROOT, path)) as f:
        return json.load(f)


def _check_schema(config_path, schema_path):
    config = _load(config_path)
    schema = _load(schema_path)
    try:
        jsonschema.validate(config, schema)
        print(f"PASS schema: {config_path}")
        return True
    except jsonschema.ValidationError as exc:
        print(f"FAIL schema: {config_path}: {exc.message}")
        return False


def _check_schedule():
    observed = _load("config/challenge.schedule.observed.json")["levels"]
    recomputed = recompute_schedule(
        Decimal(observed[0]["starting_balance"]),
        Decimal("0.30"),
        SCHEDULE_PIPS_ASSUMPTION,
        len(observed),
    )

    all_passed = True
    for obs, calc in zip(observed, recomputed):
        obs_ending = Decimal(obs["ending_balance"])
        if obs_ending == calc["ending_balance"]:
            print(f"PASS schedule level {obs['level']}: ending_balance {obs_ending}")
        else:
            print(
                f"FAIL schedule level {obs['level']}: ending_balance "
                f"observed={obs_ending} recomputed={calc['ending_balance']}"
            )
            all_passed = False

    level_1_risk_money = Decimal(observed[0]["risk_money"])
    thirty_percent_of_start = Decimal(observed[0]["starting_balance"]) * Decimal("0.30")
    print(
        "INFO Level 1 risk_money is "
        f"{level_1_risk_money} but 30% of starting_balance is "
        f"{thirty_percent_of_start} — known, registered discrepancy "
        "(see docs/pine-audit/unresolved-rules.md); does not fail validation."
    )

    return all_passed


def main() -> int:
    checks = [
        _check_schema("config/strategy.baseline.json", "config/schema/strategy.schema.json"),
        _check_schema(
            "config/challenge.schedule.observed.json",
            "config/schema/challenge_schedule.schema.json",
        ),
        _check_schedule(),
    ]
    return 0 if all(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
