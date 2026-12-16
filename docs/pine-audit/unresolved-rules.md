# Unresolved-Rule Register

Phase 1 registers these open items; it does not resolve them. No later
phase may silently assume an answer — each must be explicitly closed
(with its `Status:` updated and a note on how it was decided) before the
behavior it gates ships. Items 1–8 are verbatim from the design doc's
"Open items this phase must register but not resolve" (itself verbatim
from the master spec, §3). Item 9 was surfaced empirically while
building Task 5/6's challenge-schedule recomputation. Item 10 was raised by
the Phase 1 final review.

## 1. Risk interpretation

- **Description:** 30% risk label vs. displayed Risk Money/lot-size
  formulas need formula-level verification; keep target sizing and
  stop-based risk separate.
- **Why unresolved:** Phase 1 only recomputed `profit_goal`/
  `ending_balance`/`lot_size` against the observed schedule (see item 9
  for what that recomputation found); it did not derive or verify a
  stop-based risk model from the Pine source's own risk-sizing inputs
  (`riskPct`, `t1RiskShare`, `useRiskSize`).
- **Impact:** Blocks Phase 5 (challenge manager) and Phase 6 (risk and recovery manager) — risk sizing must
  not conflate the spreadsheet's display-only 30% target with an actual
  stop-distance-based risk calculation.
- **Status:** open
- **Related spec section:** master spec §3.2; Pine audit §2 (G8 — Risk
  and daily limits).

## 2. First level discrepancy

- **Description:** Level 1 Risk Money is $11.28 while 30% of $50 is
  $15.00.
- **Why unresolved:** Cross-reference item 9 below — this is the same
  discrepancy, now empirically characterized (not just observed) by
  `scripts/recompute_schedule.py` and
  `tests/test_challenge_schedule.py::test_known_level_1_risk_money_discrepancy_is_documented_not_hidden`.
- **Impact:** Blocks Phase 5 and Phase 6 — whatever formula actually produced $11.28
  must be identified before Risk Money is trusted as a real risk figure
  for Level 1.
- **Status:** open
- **Related spec section:** master spec §3.2.

## 3. 20-pip assumption

- **Description:** challenge manager must use realized net P&L, not
  assume every setup earns exactly 20 pips.
- **Why unresolved:** Phase 1's `recompute_schedule.py` deliberately
  takes `pips` as a parameter (hardcoded to the spreadsheet's 20-pip
  assumption in `scripts/validate_config.py`'s `SCHEDULE_PIPS_ASSUMPTION`)
  purely to reproduce the reference schedule — it is not a claim that
  real trades net exactly 20 pips.
- **Impact:** Blocks Phase 5 (challenge manager) and Phase 9
  (backtester) — level progression must be driven by actual closed-trade
  P&L, with the 20-pip schedule kept only as a reference/display
  artifact.
- **Status:** open
- **Related spec section:** master spec §2.9; `config/challenge.schedule.observed.json`.

## 4. Account mode

- **Description:** does the MT5 account support hedging (independent
  Trade 1 + Trade 2 positions) or is it netting-only?
- **Why unresolved:** Not something Phase 1 (config/docs/audit only) can
  determine — it depends on the broker account the project owner
  ultimately connects, not on anything in this repository.
- **Impact:** Blocks Phase 7 (execution EA and Python supervisor) — confirmed-decision #3 ("Keep
  both Trade 1 and Trade 2") requires a hedging account to hold both
  legs independently; a netting account needs an explicit, deliberate
  fallback design, not a silent collapse of the two legs.
- **Status:** open
- **Related spec section:** master spec §2.2 (decision 3); `docs/architecture/overview.md` ("Execution authority" — hedging vs. netting note).

## 5. Trade 2 timeframe

- **Description:** evaluate confirmation on the 5-minute breakout chart
  or a separate 1-minute stream?
- **Why unresolved:** The Pine source's own comments (and `t2Entry`'s
  tooltip) suggest the 1-minute chart to match the original video, while
  `bkTfMin` defaults to 5 for the breakout candle — Phase 1's audit
  recorded both defaults (Pine audit §2, G1/G9) without picking one for
  live execution.
- **Impact:** Blocks Phase 2/3 (PineTS and native MQL5 engines) — both
  independent re-implementations must agree on which timeframe drives
  Trade 2's confirmed-close check.
- **Needed to close:** the script has one data stream, the chart's (it makes
  no `request.` calls), so Trade 2 confirms on chart candles. Confirming on
  1m means running the whole chart on 1m, which also changes EMA 200, both
  RSIs, divergence, swing strength (10 bars is 10 minutes on 1m and 50 on
  5m, which moves fib 1 and the golden zone), exit checks and trailing. A
  separate 1m stream with 5m indicators would change the source. From the
  owner: (a) 1m or 5m chart for Trade 2 confirmation; (b) the chart
  timeframe, Trade 2 entry mode, symbol and data feed, date range and Bar
  Magnifier setting behind the spec §1.1 backtest (33 trades).
- **Status:** open
- **Related spec section:** master spec §3; Pine audit §2 (G1, G9).

## 6. Pine source defaults

- **Description:** chart timeframe vs. breakout timeframe must be stated
  explicitly for execution.
- **Why unresolved:** Same root cause as item 5 — `bkTfMin` (breakout
  confirmation candle size) is independent of whatever timeframe the
  chart itself is running on, and the Pine source's comments assume a
  human will set both consistently (e.g. "use the 1m chart to match the
  video's 1-minute entries"). No execution-time default has been chosen.
- **Impact:** Blocks Phase 2/3/7 — an automated system has no chart to
  "run on"; the equivalent bar-source timeframe for both engines and the
  EA must be pinned explicitly.
- **Needed to close:** from the owner: (a) whether the baseline's
  `timeframe: "5m"` means the chart timeframe or the breakout candle
  (`bkTfMin`), which are independent; (b) that the breakout candle stays 5
  minutes (spec §2.4); (c) the chart timeframe. It must divide `bkTfMin`
  (source line 57): on a 15m chart the breakout is checked on 15m closes.
  Evidence, not a decision: source lines 35 and 153 recommend 1m to match
  the video; the spec §1.1 backtest and the baseline config say 5m.
- **Status:** open
- **Related spec section:** Pine audit §2 (G1 — `bkTfMin`), §4 (session/range tracking).

## 7. Execution signal authority

- **Description:** TradingView alerts vs. native MQL5 engine as the live
  signal provider, after parity testing.
- **Why unresolved:** Phase 1 documented the rule that only one engine
  may be the active signal provider at a time (`docs/architecture/overview.md`,
  "Execution authority"), but did not yet build either engine, so there
  is nothing to parity-test and no choice to make.
- **Impact:** Blocks Phase 4 (parity framework) and Phase 7 (EA/supervisor
  wiring) — the supervisor needs a definite answer before it can subscribe
  to a single signal source.
- **Status:** open
- **Related spec section:** master spec §2.7; `docs/architecture/overview.md` ("Execution authority").

## 8. Live risk approval

- **Description:** the 30% challenge setting is a spreadsheet parameter,
  not permission to bypass stop-based risk/margin checks.
- **Why unresolved:** This is a standing safety constraint, not a
  question Phase 1 could resolve — `config/strategy.baseline.json`'s
  `execution.live_trading` is `false` by construction, and remains
  `false` until the project owner explicitly approves live trading
  (decision 19, `docs/architecture/decisions.md`).
- **Impact:** Blocks Phase 6 (risk manager), Phase 7 (EA execution) and Phase 10 (deployment readiness) —
  no component may size a live order purely off the 30% display figure;
  real margin and stop-distance checks are mandatory regardless of what
  the challenge schedule shows.
- **Status:** open
- **Related spec section:** master spec §2.14 (safety requirements); `docs/architecture/decisions.md` (decision 19).

## 9. Level 1 risk-money formula (empirical finding, Task 5/6)

- **Description:** `scripts/recompute_schedule.py` reproduces all 30
  observed `ending_balance`/`profit_goal`/`lot_size` values exactly
  (full-precision chaining between levels, rounding `ROUND_HALF_UP` for
  display only). Chaining the *rounded* balance instead reproduces only 5
  of the 30 ending balances, so no consumer may feed a displayed value
  back in; `recompute_level` returns `ending_balance_exact` for that
  purpose. This describes the spreadsheet only: live level progression
  must use the broker-reconciled realised balance. It does
  **not** reproduce `risk_money`. Inspecting the observed schedule shows
  `risk_money` at level N equals `profit_goal` at level N−1 for every
  level from 2 through 30 (e.g. Level 2's risk_money $15.00 = Level 1's
  profit_goal $15.00; Level 20's risk_money $1,686.83 = Level 19's
  profit_goal $1,686.83). Level 1 has no preceding level, and its
  risk_money of $11.28 fits neither that shift pattern nor 30% of its
  $50.00 starting balance ($15.00) — it appears to come from a formula
  not present anywhere else in the schedule.
- **Why unresolved:** Phase 1's scope is recompute-and-compare, not
  reverse-engineering the spreadsheet's original author's intent;
  cross-referenced by item 2 above and pinned by
  `tests/test_challenge_schedule.py::test_known_level_1_risk_money_discrepancy_is_documented_not_hidden`.
- **Impact:** Blocks Phase 5 (challenge manager) and Phase 6 (risk manager) — until the real
  origin of $11.28 is known, Level 1's risk_money must not be trusted as
  a model for computing any other level's risk money.
- **Status:** open
- **Related spec section:** master spec §3.2; `scripts/recompute_schedule.py`; `config/challenge.schedule.observed.json`.

## 10. Same-bar cancel of the confirmed-close Trade 2 order

- **Description:** unverified, but TradingView's documentation suggests it is
  likely: in confirmed-close mode (the baseline) the Strategy Tester may
  never receive Trade 2.
- **Evidence in the frozen source:** on a confirmed fill, line 609 calls
  `strategy.entry("Zone Buy"/"Zone Sell")` with no price (a market order).
  In the same execution, lines 854–855 call `strategy.cancel("Zone Buy")`
  and `strategy.cancel("Zone Sell")`, because the condition at line 846
  includes `not confMode`.
- **Documented behaviour:** the Strategies page
  (https://www.tradingview.com/pine-script-docs/concepts/strategies/) says
  "The strategy.cancel() and strategy.cancel_all() commands can cancel
  orders of any type, including market orders." and "either command can
  cancel a market order only if its call occurs on the same script execution
  as the order placement command."
- **Why unresolved:** nothing has been run on TradingView. The quotes are
  from the v6 docs and the script is `//@version=5`; the `strategy.cancel`
  reference page did not render; and the docs do not say whether a
  `process_orders_on_close` fill can happen before a later command in the
  same execution.
- **If true:** the tester has no Trade 2, but still gets Trade 1's widened
  stop (lines 814–816) and its reduced after-Trade-2 target (lines 596–598),
  both sent at line 862. Trade 1's tester result would then be distorted as
  well. The script's own table is unaffected.
- **Required test (Phase 2, before any engine copies this behaviour):**
  1. Add the frozen script, unchanged, to an EURUSD chart and set "Trade 2
     entry" to "Confirmed close in zone".
  2. Choose a date range where the chart shows "2ND" markers (Trade 2 taken).
  3. In Strategy Tester, List of Trades, count the entries whose signal is
     "Golden zone confirmed" and compare with the number of markers. None
     while markers exist confirms the drop.
  4. To isolate the mechanism, run this separate probe script:

     ```pine
     //@version=5
     strategy("probe: same-bar cancel", overlay=true, process_orders_on_close=true, pyramiding=2)
     if bar_index == last_bar_index - 20
         strategy.entry("Control", strategy.long, qty=1)
         strategy.entry("Cancelled", strategy.long, qty=1)
         strategy.cancel("Cancelled")
     ```

     If the documentation holds, only "Control" appears in List of Trades.
- **Impact:** Blocks Phase 2 (TradingView validation): it decides whether the
  Strategy Tester can be the reference for Trade 2 (decision 20). Any fix
  changes the frozen source and needs the owner's approval and a new
  checksum.
- **Status:** open
- **Related spec section:** master spec §2.6; Pine audit §5 and §6.
