from decimal import Decimal, ROUND_HALF_UP

CENTS = Decimal("0.01")


def recompute_level(starting_balance: Decimal, risk_percent: Decimal, pips: int) -> dict:
    """Recompute one challenge level.

    The spreadsheet carries full precision from level to level and only
    rounds for display (confirmed empirically: rounding the running
    balance at every level, rather than only when displaying it,
    reproduces only 6 of the observed 30 ending balances; carrying the
    exact running balance forward reproduces all 30). ``ending_balance``
    in the returned dict is the rounded (display) value;
    ``ending_balance_exact`` is the unrounded value callers must chain
    forward to the next level's ``starting_balance``.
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
