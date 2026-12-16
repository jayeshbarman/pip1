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
    assert len(observed) == len(recomputed) == 30
    for obs, calc in zip(observed, recomputed):
        assert Decimal(obs["ending_balance"]) == calc["ending_balance"], (
            f"Level {obs['level']}: observed {obs['ending_balance']} "
            f"!= recomputed {calc['ending_balance']}"
        )


def test_recomputed_schedule_matches_observed_profit_goal_and_lot_size():
    # ending_balance alone can't catch a tampered or mis-derived profit_goal
    # or lot_size (e.g. ending_balance right, lot_size wrong) — compare both.
    observed = _load_observed()
    recomputed = recompute_schedule(Decimal("50.00"), Decimal("0.30"), 20, 30)
    assert len(observed) == len(recomputed) == 30
    for obs, calc in zip(observed, recomputed):
        assert Decimal(obs["profit_goal"]) == calc["profit_goal"], (
            f"Level {obs['level']}: profit_goal observed {obs['profit_goal']} "
            f"!= recomputed {calc['profit_goal']}"
        )
        assert Decimal(obs["lot_size"]) == calc["lot_size"], (
            f"Level {obs['level']}: lot_size observed {obs['lot_size']} "
            f"!= recomputed {calc['lot_size']}"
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


def test_schedule_schema_rejects_missing_required_field():
    import jsonschema
    with open(os.path.join(ROOT, "config/schema/challenge_schedule.schema.json")) as f:
        schema = json.load(f)
    with open(os.path.join(ROOT, "config/challenge.schedule.observed.json")) as f:
        config = json.load(f)
    del config["levels"][0]["ending_balance"]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(config, schema)


def test_schedule_schema_rejects_wrong_type_for_pips():
    import jsonschema
    with open(os.path.join(ROOT, "config/schema/challenge_schedule.schema.json")) as f:
        schema = json.load(f)
    with open(os.path.join(ROOT, "config/challenge.schedule.observed.json")) as f:
        config = json.load(f)
    config["levels"][0]["pips"] = "20"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(config, schema)


def test_schedule_schema_rejects_non_decimal_money_string():
    import jsonschema
    with open(os.path.join(ROOT, "config/schema/challenge_schedule.schema.json")) as f:
        schema = json.load(f)
    with open(os.path.join(ROOT, "config/challenge.schedule.observed.json")) as f:
        config = json.load(f)
    config["levels"][0]["starting_balance"] = "fifty dollars"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(config, schema)


def test_recompute_schedule_module_documents_its_limits():
    # I3 (review finding): the only warning about unrounded chaining lived
    # in recompute_level's docstring, cited the wrong match count ("6 of
    # 30" — the real figure under rounded chaining is 5 of 30), had no
    # docstring on recompute_schedule itself, and said nothing about
    # lot_size being a display reference rather than a real order volume.
    import recompute_schedule as mod
    module_doc = mod.__doc__ or ""
    schedule_doc = mod.recompute_schedule.__doc__ or ""
    assert "6 of the observed 30" not in (mod.recompute_level.__doc__ or "")
    assert "5 of the observed 30" in (mod.recompute_level.__doc__ or "")
    assert "reproduction" in module_doc or "reproduction" in schedule_doc
    assert "lot_size" in module_doc or "lot_size" in schedule_doc


def test_schedule_schema_rejects_malformed_risk_percent():
    import jsonschema
    with open(os.path.join(ROOT, "config/schema/challenge_schedule.schema.json")) as f:
        schema = json.load(f)
    with open(os.path.join(ROOT, "config/challenge.schedule.observed.json")) as f:
        config = json.load(f)
    config["levels"][0]["risk_percent"] = "banana"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(config, schema)
