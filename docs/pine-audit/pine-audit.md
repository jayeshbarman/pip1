# Pine Source Audit

Subject: `reference/pine/tokyo_breakout_golden_zone_v2.pine` (frozen,
verbatim, checksum-guarded — see `reference/pine/CHECKSUM.sha256`).
Mechanically cross-checked by `scripts/check_audit_completeness.py` and
`tests/test_pine_audit_completeness.py`: every input name and every
order-submission label found in the source must appear literally in this
document. Line numbers below refer to the frozen source as it exists in
this repository.

## 1. Inputs

86 inputs across 11 groups (`G1`–`G11`), matching the source's own group
comments.

### G1 — Sessions

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `tzS` | G1 | string | `"UTC"` | Timezone used to read every session string below. |
| `rangeSrc` | G1 | string (choice) | `"Asian session"` | Which session's high/low becomes the breakout range: `"Tokyo session"` or `"Asian session"`. |
| `tokyoSess` | G1 | session | `"0000-0700"` | Tokyo session window, used both as a possible range source and for the always-on Tokyo range filter (G3). |
| `asiaSess` | G1 | session | `"0000-0700"` | Asian session window, the default range source. |
| `entrySess` | G1 | session | `"0700-1600"` | Trade 1 and Trade 2 may only open inside this window, after the range session ends. |
| `bkTfMin` | G1 | int | `5` | Breakout confirmation candle size in minutes (`0` = use the chart's own timeframe). |

### G2 — Trade 1 (breakout)

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `slMode` | G2 | string (choice) | `"Half range"` | SL/TP method: `"Half range"` (SL = half the range, TP = SL × reward:risk) or `"Fixed pips"`. |
| `rrTarget` | G2 | float | `2.0` | Reward:risk multiplier used in half-range mode. |
| `slPips` | G2 | float | `17.5` | Fixed-pips-mode stop loss. |
| `tpPips` | G2 | float | `21.0` | Fixed-pips-mode take profit. |
| `qtyUnits` | G2 | float | `100000` | Position size in units when risk-based sizing is off; also Trade 2's default size. |
| `maxTrades` | G2 | int | `1` | Max breakout (Trade 1) attempts per day. |
| `allowLong` | G2 | bool | `true` | Enables Buy breakouts. |
| `allowShort` | G2 | bool | `true` | Enables Sell breakouts. |
| `monFriOnly` | G2 | bool | `true` | Restricts trading to Monday–Friday. |
| `useTimeExit` | G2 | bool | `true` | Forces any open trade closed at `closeHour` or on a new day. |
| `closeHour` | G2 | int | `23` | End-of-day close hour (0–23). |
| `pipOverride` | G2 | float | `0.0` | Manual pip size (`0` = auto-detect from `syminfo.mintick`). |

### G3 — Tokyo range filter

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `useTokyo` | G3 | bool | `true` | Enables the Tokyo-range breakout filter (skip the breakout if Tokyo's range is outside bounds). |
| `tokyoMax` | G3 | float | `45.0` | Max Tokyo range in pips for a breakout to qualify. |
| `tokyoMin` | G3 | float | `0.0` | Min Tokyo range in pips (`0` = off). |
| `needTkDone` | G3 | bool | `false` | Requires the Tokyo session to have finished before a breakout counts. |

### G4 — Costs

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `spreadPips` | G4 | float | `1.0` | Spread cost per trade, in pips. |
| `commPips` | G4 | float | `0.0` | Commission per round turn, in pips (table/stats only). |

### G5 — Display

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `showRange` | G5 | bool | `true` | Draws the range high/low lines. |
| `showShade` | G5 | bool | `true` | Shades the range session on the chart. |
| `showTrades` | G5 | bool | `true` | Draws SL/TP boxes and result labels for every trade. |
| `showSkips` | G5 | bool | `true` | Marks breakouts skipped by filters. |
| `showTable` | G5 | bool | `true` | Shows the comparison table. |
| `tablePos` | G5 | string (choice) | `"Top Right"` | Comparison table corner. |
| `hiColor` | G5 | color | `#2962ff` | Range-high line color. |
| `loColor` | G5 | color | `#ff6d00` | Range-low line color. |
| `winColor` | G5 | color | green | Winning-trade color. |
| `lossColor` | G5 | color | red | Losing-trade color. |

### G6 — Trade 2 (recovery from the golden zone)

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `useFib` | G6 | bool | `true` | Enables Trade 2 entirely. |
| `swingLen` | G6 | int | `10` | Bars each side required to confirm the swing pivot used as fib 1. |
| `fibZoneLo` | G6 | float | `0.5` | Golden zone lower edge (fib ratio). |
| `fibZoneHi` | G6 | float | `0.618` | Golden zone upper (deep) edge (fib ratio). |
| `fibEntryLvl` | G6 | float | `0.56` | Fib level of the Trade 2 limit/confirmed-close entry. |
| `fibEntryTol` | G6 | float | `0.0` | Entry tolerance in pips (fills slightly before the exact level). |
| `fibStopLvl` | G6 | float | `1.0` | Fib level of the Trade 2 stop (before buffer). |
| `fibStopBuf` | G6 | float | `1.0` | Buffer in pips added beyond `fibStopLvl`. |
| `basketPips` | G6 | float | `4.0` | Trade 1's "entry + N pips" exit once Trade 2 opens. |
| `fibMinRR` | G6 | float | `0.0` | Minimum reward:risk required to arm Trade 2 (`0` = off). |
| `fibMoveSL` | G6 | bool | `true` | Widens (never tightens) Trade 1's stop to Trade 2's stop once armed. |
| `showFib` | G6 | bool | `true` | Draws the fib levels, golden zone box, and Trade 2 stop line. |
| `fibColor` | G6 | color | `#ffd600` | Golden zone color. |
| `stopColor` | G6 | color | `#ff4fd8` | Trade 2 stop line color. |
| `legColor` | G6 | color | gray | Fib 0/1 and swing leg line color. |

### G7 — Exits after Trade 2 opens

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `t1Mode` | G7 | string (choice) | `"Entry + N pips"` | Trade 1's exit once Trade 2 is open: `"Entry + N pips"`, `"Own TP"`, or `"Trade 2 target"`. |
| `t2Mode` | G7 | string (choice) | `"Same exit as trade 1"` | Trade 2's exit: same as Trade 1, `"Fixed TP"`, `"Trailing stop"`, `"Fixed TP + trailing stop"`, or `"Beyond fib 0"`. |
| `t2BufPips` | G7 | float | `1.0` | Buffer in pips for the `"Beyond fib 0"` target. |
| `t2TpPips` | G7 | float | `10.0` | Fixed TP distance in pips for Trade 2's fixed-TP modes. |
| `trailPips` | G7 | float | `10.0` | Trailing stop distance in pips. |
| `trailAfter` | G7 | int | `5` | Minutes after Trade 2 opens before the trailing stop starts. |

### G8 — Risk and daily limits

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `useRiskSize` | G8 | bool | `false` | Sizes both trades from the risk budget instead of `qtyUnits`. |
| `riskPct` | G8 | float | `0.5` | Risk per setup, % of equity, Trade 1 + Trade 2 combined. |
| `t1RiskShare` | G8 | float | `50.0` | % of the risk budget allotted to Trade 1's original stop. |
| `maxUnits` | G8 | float | `1000000` | Cap on units per trade when risk-sizing. |
| `maxDayLoss` | G8 | float | `0.0` | Net pips of daily loss that halts new setups (`0` = off). |
| `stopAfterWin` | G8 | bool | `false` | Halts new setups for the day after a profitable day. |

### G9 — Trade 2 entry confirmation

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `t2Entry` | G9 | string (choice) | `"Limit in zone"` | Trade 2 fill mechanism: `"Limit in zone"` or `"Confirmed close in zone"`. This is the project's selected baseline (`confirmed_close_in_zone`). |
| `needRej` | G9 | bool | `true` | Requires a qualifying rejection wick for a confirmed-close entry. |
| `wickMin` | G9 | float | `50.0` | Minimum rejection wick, % of the candle's range. |
| `needDiv` | G9 | bool | `false` | Requires a confirmed RSI divergence for a confirmed-close entry. |
| `rsiLen` | G9 | int | `14` | RSI length used for Trade 2's own divergence confirmation. |
| `divPivLen` | G9 | int | `3` | Bars each side needed to confirm a price pivot for Trade 2's divergence check. |
| `divLook` | G9 | int | `30` | Bars a confirmed Trade-2 divergence remains valid. |

### G10 — 200 EMA

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `showEma` | G10 | bool | `true` | Plots the EMA on the chart. |
| `emaLen` | G10 | int | `200` | EMA length. |
| `emaSrc` | G10 | source | `close` | EMA input source. |
| `useEmaFilt` | G10 | bool | `false` | Trade 1 filter: only breakout on the EMA's trend side. Off in the baseline profile. |
| `useEmaT2` | G10 | bool | `false` | Trade 2 filter: only arm the golden-zone order on the EMA's trend side. Off in the baseline profile. |
| `emaColor` | G10 | color | yellow | EMA plot color. |

### G11 — RSI Divergence (chart + Trade 1 filter)

| Name | Group | Type | Default | Purpose |
|---|---|---|---|---|
| `showDiv` | G11 | bool | `true` | Draws divergence labels on the price chart. |
| `useDivFilt` | G11 | bool | `false` | Trade 1 filter: requires a recent divergence before the breakout. Off in the baseline profile. |
| `divValid` | G11 | int | `30` | Bars a confirmed chart divergence remains valid for the Trade 1 filter. |
| `dvLen` | G11 | int | `14` | RSI length for the chart-divergence calculation. |
| `lbL` | G11 | int | `5` | Pivot lookback, bars to the left. |
| `lbR` | G11 | int | `5` | Pivot lookback, bars to the right (also the confirmation delay). |
| `dvMax` | G11 | int | `60` | Max bars allowed between the two pivots of a divergence. |
| `dvMin` | G11 | int | `5` | Min bars required between the two pivots of a divergence. |
| `plotBull` | G11 | bool | `true` | Enables regular bullish divergence detection/plotting. |
| `plotHBull` | G11 | bool | `true` | Enables hidden bullish divergence detection/plotting. |
| `plotBear` | G11 | bool | `true` | Enables regular bearish divergence detection/plotting. |
| `plotHBear` | G11 | bool | `true` | Enables hidden bearish divergence detection/plotting. |

## 2. State variables (`var`-declared)

**Trade 1 ("v*") state** — `vActive`, `vDir`, `vEntry`, `vSL`, `vTP`,
`vSL0`/`vTP0` (original SL/TP before any Trade-2-triggered change),
`vEntryBar`, `vEntryDay`, `vTaken` (passed the enabled filters),
`vPass` (passed every filter, enabled or not — feeds the "Filtered"
comparison column), `vReal` (actually sent to the Strategy Tester),
`vQty`, `vBudget` (risk-sized budget, `na` when risk sizing is off).
Drawing handles: `dTP`, `dSL`, `dLn`.

**Trade-2 arming engine ("f*" prefix, pre-fill)** — `fOn` (Trade 1 open
and Trade 2 still possible), `fDir`, `fStart` (breakout bar), `fOrig`
(fib 1: swing high for sells / swing low for buys), `fOrigBar`, `fExt`
(fib 0: furthest point reached toward Trade 1's TP), `fExtBar`,
`fTakenDay`/`fPassDay` (carry Trade 1's own taken/pass flags forward to
whatever Trade 2 eventually fills), `zArmed` (limit order live for the
next bar), `zLimit`, `zSL`, `zTgt`, `zDeep` (the 0.618 edge a confirmed
close must clear), `zQty`, `zRemain` (risk budget left for Trade 2).

**Trade 2 filled ("f*" prefix, post-fill)** — `fActive`, `fEntry`, `fSL`,
`fTP`, `fEntryBar`, `fEntryDay`, `fEntryTime`, `fQty`, `fBest` (best
price since entry, for the trailing stop), `fTrailOn`, `fTaken`,
`fPass`. Drawing handles: `fbTP`, `fbSL`, `fbLn`.

**Fib drawing of the current swing** — `fZone` (golden-zone box), `fLeg`
(fib-1→fib-0 leg line), `fDraw` (array of fib level lines), `fTags`
(array of their labels).

**Stat arrays** (`stAll`, `stPass`, `stFib`, `stFibP`) — each a 12-slot
`array<float>` per the source's own comment: `[0]` trades, `[1]` wins,
`[2]` gross win pips, `[3]` gross loss pips, `[4]` equity, `[5]` peak,
`[6]` max drawdown, `[7]` current streak (signed), `[8]` longest winning
streak, `[9]` longest losing streak, `[10]` number of winning streaks,
`[11]` number of losing streaks. `stAll` = every trade (Trade 1 + Trade
2); `stPass` = trades that passed every filter; `stFib` = Trade 2 only;
`stFibP` = Trade 2 only, filtered.

**Range/session tracking** — `aHigh`, `aLow`, `rangeTime`, `rangeReady`,
`tradesToday`, `dayNet` (net pips since the range session started);
Tokyo-specific duplicates `tkHigh`, `tkLow`, `tkTime`, `tkFinished`.

**Swing leg** — `legLo`, `legLoBar`, `legHi`, `legHiBar`.

**Trade-2 RSI divergence confirmation state** — `lastPLp`, `lastPLr`,
`lastPHp`, `lastPHr` (last pivot price/RSI pairs), `bullDivAt`/
`bullDivPiv`, `bearDivAt`/`bearDivPiv` (bar the divergence was confirmed
/ the pivot bar itself).

**Chart RSI divergence state** — `lastBullBar`, `lastBearBar` (bar a
chart divergence last became known).

**Table** — `tb`, the 3×15 comparison table.

## 3. Calculation blocks

- **Pip size and costs** (lines 206–212): `pip` auto-detects from
  `syminfo.mintick` (5-digit/3-digit symbols use `mintick × 10`) unless
  `pipOverride` is set; `costPips = spreadPips + commPips`.
- **200 EMA** (lines 214–218): `ema200 = ta.ema(emaSrc, emaLen)`, plotted
  when `showEma`.
- **RSI divergence, regular/hidden, Trade 1 filter** (lines 220–262):
  `osc = ta.rsi(close, dvLen)`; pivots confirmed `lbR` bars later via
  `ta.pivotlow`/`ta.pivothigh` (no repainting); regular/hidden bullish
  and bearish conditions compare the new pivot's RSI and price against
  the previous one, gated by `dvMin`/`dvMax` bars between pivots;
  `bullDivRecent`/`bearDivRecent` stay true for `divValid` bars after the
  signal becomes known.
- **Session/range tracking** (lines 264–326): `aHigh`/`aLow` track the
  selected range session's high/low, reset on `rangeNew`; `rangeFresh`
  requires the range to have closed within the last trading day. A
  parallel block tracks `tkHigh`/`tkLow`/`tkFinished` for the
  always-tracked Tokyo session (used by the Tokyo range filter
  regardless of `rangeSrc`). `bkClose`/`bkBars` confirm the breakout only
  on the close of a `bkTfMin`-minute candle.
- **Swing/fib-1 identification** (lines 328–347): `pivLo`/`pivHi` =
  `ta.pivotlow`/`pivothigh(low/high, swingLen, swingLen)`; `legLo`/`legHi`
  extend to any new lower low / higher high made after the confirmed
  pivot, until the next breakout resets them.
- **Trade 2 RSI divergence confirmation** (lines 349–376): independent
  of the chart divergence block above — uses `divPivLen`-bar-confirmed
  price pivots (`dPL`/`dPH`) and `rsiV = ta.rsi(close, rsiLen)` to flag
  `bullDivAt`/`bearDivAt` only when the new pivot is lower/higher-or-equal
  in price but opposite in RSI versus the last one.
- **Trade 1 entry/SL/TP** (lines 693–780): `canSig` gates on a confirmed
  bar, closed breakout candle, fresh range, outside the range session,
  inside the entry window, weekday allowed, under `maxTrades`, no trade
  already open, under `maxDayLoss`, and not stopped-after-win;
  `longSig`/`shortSig` additionally require close beyond `aHigh`/`aLow`.
  SL/TP come from `slMode` (half-range vs. fixed pips); quantity comes
  from `qtyUnits` or, if `useRiskSize`, from `riskPct` × `t1RiskShare`.
  `takenBar` (passes enabled filters) vs. `vPass`/`filtOk` (passes every
  filter) feed the "All breakouts" vs. "Filtered" comparison columns.
- **Trade 2 fib-zone arming and confirmed-close fill** (lines 554–614,
  782–823): while `fOn`, each confirmed close recomputes `fExt` (fib 0)
  and the zone (`fibZoneLo`/`fibZoneHi`), arms a limit order (`zArmed`)
  once price has reversed into profitable territory relative to Trade 1
  (`fDir * (zEntry - vEntry) < 0`) and the target/EMA filters pass, and
  disarms (`fOn := false`) once price breaks through the stop level
  first. In `"Confirmed close in zone"` mode (`confMode`), a touch of the
  zone (`zTouch`) only fills when the candle's rejection wick
  (`needRej`/`wickMin`), zone-hold (`holds`), divergence (`needDiv`), and
  target-direction checks all pass; in `"Limit in zone"` mode, the
  Strategy Tester's own limit order fills on a bare touch.
- **Trailing stop** (lines 670–684): active only when `t2Mode` is
  `"Trailing stop"` or `"Fixed TP + trailing stop"`; starts `trailAfter`
  minutes after Trade 2's entry, then tightens (never loosens) the stop
  to `trailPips` behind the best price reached.
- **Exits after Trade 2 opens** (`f_t1Tgt`/`f_t2Tgt`, lines 486–494):
  Trade 1's exit is `t1Mode`-selected (`"Entry + N pips"` uses
  `basketPips`); Trade 2's exit is `t2Mode`-selected (fixed TP, trailing
  stop, same as Trade 1, or beyond fib 0 with `t2BufPips` buffer).
- **Daily limits** (lines 694, 690–691, 147–149): `dayOk` blocks new
  setups once `dayNet` breaches `-maxDayLoss`; `stopAfterWin` blocks new
  setups once `dayNet > 0`; the Trade-2 engine itself is force-closed at
  `closeHour` or when a new range session starts.
- **Comparison table stats** (lines 878–970): `f_stats`/`f_streaks`
  derive win rate, net pips, profit factor, drawdown, and win/loss streak
  length/average from the 12-slot stat arrays, rendered into the
  "All breakouts" vs. "Filtered" columns plus a Trade-2-only row.

## 4. Order-submission paths

Every `strategy.entry`/`strategy.exit`/`strategy.cancel`/
`strategy.close_all` call site in the source:

| Line | Call | Label(s) | Side | Trigger condition | Qty source |
|---|---|---|---|---|---|
| 769 | `strategy.entry` | `"Buy"` | long | Trade 1 breakout, `longSig and takenBar`, flat (`strategy.position_size == 0`) | `q1` (fixed `qtyUnits` or risk-sized) |
| 770 | `strategy.exit` | `"Buy Exit"` (bracket on `"Buy"`) | — | immediate (placed with the entry) | — (stop/limit only) |
| 772 | `strategy.entry` | `"Sell"` | short | Trade 1 breakout, `shortSig and takenBar`, flat | `q1` |
| 773 | `strategy.exit` | `"Sell Exit"` (bracket on `"Sell"`) | — | immediate (placed with the entry) | — |
| 609 | `strategy.entry` | `"Zone Buy"` / `"Zone Sell"` | long/short | Trade 2 **confirmed-close** fill (`confMode and fTaken`, inside the `zArmed and vActive` fill block) | `fQty` (= `qFill`, risk-sized or `zQty`) |
| 612 | `strategy.exit` | `"Zone Buy Exit"` / `"Zone Sell Exit"` (bracket on the above) | — | immediate (placed with the fill) | — |
| 683 | `strategy.exit` | `"Zone Buy Exit"` / `"Zone Sell Exit"` (re-issued) | — | trailing stop moved (`fTrailOn`), only when `fTaken` | — |
| 848 | `strategy.entry` | `"Zone Buy"` | long | Trade 2 **limit-in-zone** mode (`not confMode`), while `zArmed and fTakenDay` | `zQty` |
| 849 | `strategy.exit` | `"Zone Buy Exit"` (bracket on `"Zone Buy"`) | — | immediate (placed with the entry) | — |
| 851 | `strategy.entry` | `"Zone Sell"` | short | same, `fDir == -1` | `zQty` |
| 852 | `strategy.exit` | `"Zone Sell Exit"` (bracket on `"Zone Sell"`) | — | immediate | — |
| 854 | `strategy.cancel` | `"Zone Buy"` | — | not armed / confirmed-close mode (`else` branch of the limit-order block) | — |
| 855 | `strategy.cancel` | `"Zone Sell"` | — | same | — |
| 862 | `strategy.exit` | `"Buy Exit"` / `"Sell Exit"` (re-issued) | — | Trade 1's SL/TP changed (`vMod`) while still real and open | — |
| 687 | `strategy.close_all` | — | — | end-of-day time exit (`timeExitNow`) while a position is open | — |

Distinct order labels used across all of the above: `"Buy"`, `"Sell"`,
`"Buy Exit"`, `"Sell Exit"`, `"Zone Buy"`, `"Zone Sell"`,
`"Zone Buy Exit"`, `"Zone Sell Exit"`.

The `comment=` strings attached to the entry calls (shown in the
Strategy Tester's trade list, not separate order identities): Trade 1's
breakout entries use `"Tokyo BO Buy"` and `"Tokyo BO Sell"`; Trade 2's
limit-in-zone entries use `"Golden zone Buy"` and `"Golden zone Sell"`;
the end-of-day `strategy.close_all` uses `"End of day"`.
