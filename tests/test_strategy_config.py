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
