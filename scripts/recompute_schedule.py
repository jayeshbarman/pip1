"""Reference reproduction of the 30-level challenge schedule spreadsheet.

This module only reproduces the display values of the reference
spreadsheet (`config/challenge.schedule.observed.json`) for comparison
in `scripts/validate_config.py` and `tests/test_challenge_schedule.py`.
It is not a risk or position-sizing calculator:

- ``risk_percent`` is the spreadsheet's "Risk %" column used as a
  profit-TARGET rate (30% of the starting balance), not a stop-based
  risk calculation — see register item 1
  (`docs/pine-audit/unresolved-rules.md`).
- ``lot_size`` is `profit_goal / (pips * 10)`, i.e. it assumes a flat
  20-pip move and $10/pip/standard-lot for EURUSD in a USD account. It
  is rounded half-up, whereas real order volume must round down to the
  broker's step (spec §2.9). It is a display reference only, never a real
  order volume: Phase 6 (risk and recovery manager) must size real trades
  from reconciled account equity and real stop distance.
- A future challenge manager (Phase 5) must progress levels using the
  broker-reconciled realized balance, not by chaining this module's
  own output — see register item 3 (the "20-pip assumption" is a
  schedule-reproduction detail, not a trading guarantee).
"""

from decimal import Decimal, ROUND_HALF_UP

CENTS = Decimal("0.01")


def recompute_level(starting_balance: Decimal, risk_percent: Decimal, pips: int) -> dict:
    """Recompute one challenge level.

    The spreadsheet carries full precision from level to level and only
    rounds for display (confirmed empirically: rounding the running
    balance at every level, rather than only when displaying it,
    reproduces only 5 of the observed 30 ending balances; carrying the
    exact running balance forward reproduces all 30). ``ending_balance``
    in the returned dict is the rounded (display) value;
    ``ending_balance_exact`` is the unrounded value callers must chain
    forward to the next level's ``starting_balance`` — never re-feed the
    rounded ``ending_balance`` back in as the next level's input.
    """
    profit_goal_exact = starting_balance * risk_percent
    ending_balance_exact = starting_balance + profit_goal_exact
    return {
        "profit_goal": profit_goal_exact.quantize(CENTS, rounding=ROUND_HALF_UP),
        "ending_balance": ending_balance_exact.quantize(CENTS, rounding=ROUND_HALF_UP),
        "lot_size": (profit_goal_exact / Decimal(pips * 10)).quantize(
            CENTS, rounding=ROUND_HALF_UP
        ),
        "ending_balance_exact": ending_balance_exact,
    }


def recompute_schedule(start: Decimal, risk_percent: Decimal, pips: int, levels: int) -> list:
    """Chain `recompute_level` for `levels` levels, for spreadsheet reproduction only.

    Internally chains each level's *exact* (unrounded) ending balance
    forward as the next level's starting balance (see
    `recompute_level`'s docstring); the per-level dicts this returns
    carry only rounded display values (`starting_balance`,
    `profit_goal`, `lot_size`, `ending_balance`). The exact running
    balance is not returned, so do not continue a chain by passing a
    returned `ending_balance` back in as a new `start`; ask for more
    `levels` from the original start instead.
    """
    schedule = []
    balance_exact = start
    for level in range(1, levels + 1):
        result = recompute_level(balance_exact, risk_percent, pips)
        schedule.append(
            {
                "level": level,
                "starting_balance": balance_exact.quantize(CENTS, rounding=ROUND_HALF_UP),
                "profit_goal": result["profit_goal"],
                "ending_balance": result["ending_balance"],
                "lot_size": result["lot_size"],
            }
        )
        balance_exact = result["ending_balance_exact"]
    return schedule
