# Confirmed Decisions (ADR-style log)

Source: Phase 1 design doc §2.2 ("Confirmed project decisions") —
[`docs/superpowers/specs/2026-12-16-pip1-phase1-design.md`](../superpowers/specs/2026-12-16-pip1-phase1-design.md).
One entry per row of that table. These are settled; do not reopen them
without the project owner's explicit sign-off.

1. **Architecture: C.** The project owner selected architecture option "C"
   (MQL5 EA executes, Python supervises) when scoping the automation.
2. **Market: EURUSD only.** The challenge, the strategy, and the pip/lot
   math are all scoped to this one pair for now.
3. **Recovery: Keep both Trade 1 and Trade 2.** The recovery (golden-zone)
   leg is not optional scope-cutting — both legs of the strategy are kept
   and must be managed, including simultaneously where the account mode
   allows it.
4. **Strategy source: the complete Pine Script supplied by the user.**
   Nothing in the strategy's rules is invented; see
   `reference/pine/tokyo_breakout_golden_zone_v2.pine` (frozen, verbatim).
5. **Pine runner: PineTS and an independently maintained implementation,
   both tested.** Two independent reimplementations (PineTS, native MQL5)
   are compared against the Pine reference rather than trusted blindly.
6. **Execution authority: MQL5 EA.** The EA is the only component allowed
   to place, modify, or close broker orders.
7. **Supervisor: Python.** Python owns signal validation, challenge/level
   state, risk calculation, and broker reconciliation.
8. **Challenge levels: 30.** The full challenge is 30 compounding levels.
9. **Starting balance: $50.** Level 1's starting balance.
10. **Spreadsheet target: 30% profit per level.** The displayed profit
    goal for every level is 30% of that level's starting balance.
11. **Spreadsheet pip assumption: 20 pips.** The schedule's lot-size column
    assumes a 20-pip move; this is a reference assumption, not a guarantee
    every real trade nets exactly 20 pips (§2.9).
12. **Strategy Trade 2 entry: Confirmed close in zone.** Trade 2 enters at
    the close of a candle that reached the golden zone and passes
    confirmation checks, not on a plain limit-order touch.
13. **Trade 2 rejection candle: Required.** A qualifying rejection wick is
    mandatory for a confirmed-close Trade 2 entry.
14. **Minimum rejection wick: 50%.** The wick must be at least 50% of the
    candle's range.
15. **EMA200 Trade 1 filter: Off.** The 200 EMA may still be calculated and
    drawn, but it does not gate Trade 1 entries in this baseline profile.
16. **RSI divergence Trade 1 filter: Off.** Same treatment as the EMA200
    filter — calculated/drawn, not gating, for Trade 1.
17. **Trade 2 RSI divergence requirement: Off.** Trade 2's own
    confirmation does not require a divergence signal in this profile.
18. **Trade 2 EMA filter: Off.** Trade 2 is a pullback trade and is not
    restricted to the EMA's trend side by default.
19. **Live trading default: Disabled.** No component may place a real
    broker order until the project owner explicitly approves live trading
    (§2.14 safety requirements).

## Decisions added after Phase 1

Recorded 2026-12-17 on the project owner's instruction. Entries 1–19 are
unchanged.

20. **TradingView Strategy Tester is the primary execution-performance
    reference** for parity testing. The script's internal trade table is the
    secondary diagnostic reference. Spec §2.6 still applies: matching total
    profit alone is not parity. Expected differences between the two, none of
    which may be changed silently:
    - Costs: the table deducts `spreadPips + commPips` (1.0 pip by default).
      The script sets commission 0 and no slippage, so the tester charges
      nothing until its Properties are set.
    - Coverage: the tester gets only breakouts that pass the enabled filters,
      and Trade 1 only while the tester holds no position (line 766).
    - Stop and target in one bar: the table counts the stop; the tester
      follows its assumed price path through the bar.
    - On Trade 2's fill bar the table ignores take-profit.
    - **Open:** in confirmed-close mode the tester may receive no Trade 2
      (register item 10). Until that is tested, this decision cannot be
      applied to Trade 2 in the baseline mode.
## Proposed — not confirmed

Not settled. Needs the owner's confirmation before it is numbered above.

- **A TradingView validation stage comes before the PineTS
    implementation**, on branch `phase-2-tradingview-validation`, treated as
  the first part of spec §2.15's Phase 2 so that later phase numbers do not
  change.
