# Configuration to Pine input mapping

Sources: `config/strategy.baseline.json` and the frozen script
`reference/pine/tokyo_breakout_golden_zone_v2.pine` (line numbers refer to
it). `tests/test_config_input_mapping.py` checks that every config key and
every Pine input has one row, and that types, defaults, baseline values and
input limits match those two files.

The script does not read the config. Every baseline value has to be typed
into TradingView's settings by hand, and a run must record what was set.

## 1. Configuration keys

| Config key | Pine input | Type | Pine default | Baseline value | Validation requirement |
|---|---|---|---|---|---|
| `strategy.name` | — | string | — | `"Tokyo Breakout Golden Zone"` | Label only. The script's `strategy()` title is different; never compare them |
| `strategy.symbol` | — | string | — | `"EURUSD"` | Set as the chart symbol. Must be `EURUSD` (decision 2); schema accepts any string. Record the data feed |
| `strategy.version` | — | string | — | `"1.0"` | Label only |
| `strategy.timeframe` | — | string | — | `"5m"` | No Pine input. Ambiguous between chart timeframe and `bkTfMin`: register items 5 and 6 |
| `strategy.timezone` | `tzS` | string | `"UTC"` | `"UTC"` | Must be `UTC`; schema accepts any string |
| `strategy.trade_1.enabled` | — | bool | — | `true` | No enable switch (only `allowLong` / `allowShort`). Must be `true` |
| `strategy.trade_1.breakout_confirmation` | — | string | — | `"closed_candle"` | Hard-coded: a signal needs a confirmed bar that closes a `bkTfMin` candle (lines 322, 695). Must be `closed_candle`; schema accepts any string |
| `strategy.trade_1.ema200_filter` | `useEmaFilt` | bool | `false` | `false` | — |
| `strategy.trade_1.rsi_divergence_filter` | `useDivFilt` | bool | `false` | `false` | — |
| `strategy.trade_2.enabled` | `useFib` | bool | `true` | `true` | — |
| `strategy.trade_2.entry_mode` | `t2Entry` | string | `"Limit in zone"` | `"confirmed_close_in_zone"` | one of: Limit in zone; Confirmed close in zone. **Differs from Pine default; set by hand in TradingView.** `confirmed_close_in_zone` = Confirmed close in zone, `limit_in_zone` (proposed spelling) = Limit in zone. Schema needs an enum |
| `strategy.trade_2.golden_zone_low` | `fibZoneLo` | float | `0.5` | `0.5` | min 0.0, max 1.0. Script guard (line 201): not above `golden_zone_high`. Schema does not check this |
| `strategy.trade_2.golden_zone_high` | `fibZoneHi` | float | `0.618` | `0.618` | min 0.0, max 1.0. Script guard (line 201): below `fibStopLvl`. Schema does not check this |
| `strategy.trade_2.entry_level` | `fibEntryLvl` | float | `0.56` | `0.56` | min 0.0, max 1.0. Script guard (line 201): below `fibStopLvl`. Schema does not check this |
| `strategy.trade_2.require_rejection` | `needRej` | bool | `true` | `true` | Confirmed-close mode only |
| `strategy.trade_2.minimum_rejection_wick_percent` | `wickMin` | float | `50.0` | `50` | min 0.0, max 100.0. Used when `needRej` |
| `strategy.trade_2.require_rsi_divergence` | `needDiv` | bool | `false` | `false` | Confirmed-close mode only |
| `strategy.trade_2.ema_filter` | `useEmaT2` | bool | `false` | `false` | — |
| `strategy.trade_2.maximum_recovery_entries` | — | int | — | `1` | Hard-coded to one per breakout (`fOn := false`, line 594). Only `1` can be represented; schema accepts any integer from 0 |
| `strategy.execution.platform` | — | string | — | `"MT5"` | Not a Pine concept. `MT5` |
| `strategy.execution.executor` | — | string | — | `"MQL5"` | Not a Pine concept. `MQL5` (decision 6) |
| `strategy.execution.supervisor` | — | string | — | `"Python"` | Not a Pine concept. `Python` (decision 7) |
| `strategy.execution.live_trading` | — | bool | — | `false` | Must be `false`; enforced by `scripts/validate_config.py`. No Pine counterpart |
| `strategy.execution.max_concurrent_setups` | — | int | — | `1` | No input. The script allows one open setup (line 696); `maxTrades` limits setups per day, not concurrency |

## 2. Trading inputs with no configuration key

These change which trades happen or how they end, and nothing in the config
pins them. Unless decided otherwise, **the Pine default applies**. Adding
them to the config and schema is a proposed Phase 2 task, not yet done.

| Config key | Pine input | Type | Pine default | Baseline value | Validation requirement |
|---|---|---|---|---|---|
| — | `rangeSrc` | string | `"Asian session"` | not specified | one of: Tokyo session; Asian session |
| — | `tokyoSess` | session | `"0000-0700"` | not specified | `HHMM-HHMM` in `tzS` |
| — | `asiaSess` | session | `"0000-0700"` | not specified | `HHMM-HHMM` in `tzS` |
| — | `entrySess` | session | `"0700-1600"` | not specified | `HHMM-HHMM`; limits Trade 1 and the arming of Trade 2 |
| — | `bkTfMin` | int | `5` | 5 per spec §2.4; confirmation pending (register item 6) | min 0. 0 = chart. Chart timeframe must divide it (line 57) |
| — | `slMode` | string | `"Half range"` | not specified | one of: Half range; Fixed pips |
| — | `rrTarget` | float | `2.0` | not specified | min 0.1. Used when `slMode` is Half range |
| — | `slPips` | float | `17.5` | not specified | min 0.1. Used when `slMode` is Fixed pips |
| — | `tpPips` | float | `21.0` | not specified | min 0.1. Used when `slMode` is Fixed pips |
| — | `qtyUnits` | float | `100000` | not specified | min 1. Must not override challenge sizing (spec §1.11) |
| — | `maxTrades` | int | `1` | not specified | min 1. Breakouts per day |
| — | `allowLong` | bool | `true` | not specified | — |
| — | `allowShort` | bool | `true` | not specified | — |
| — | `monFriOnly` | bool | `true` | not specified | — |
| — | `useTimeExit` | bool | `true` | not specified | — |
| — | `closeHour` | int | `23` | not specified | min 0, max 23. Used when `useTimeExit` |
| — | `pipOverride` | float | `0.0` | not specified | min 0.0. 0 = auto; must give 0.0001 on EURUSD |
| — | `useTokyo` | bool | `true` | not specified | **Decides whether breakouts are skipped** |
| — | `tokyoMax` | float | `45.0` | not specified | min 1.0. Used when `useTokyo` |
| — | `tokyoMin` | float | `0.0` | not specified | min 0.0. 0 = off |
| — | `needTkDone` | bool | `false` | not specified | — |
| — | `spreadPips` | float | `1.0` | not specified | min 0.0. Table only; the Strategy Tester ignores it |
| — | `commPips` | float | `0.0` | not specified | min 0.0. Table only; the Strategy Tester ignores it |
| — | `swingLen` | int | `10` | not specified | min 1. Script guard (line 198): at most 50 when `useFib`. Bar count; sets fib 1 |
| — | `fibEntryTol` | float | `0.0` | not specified | min 0.0 |
| — | `fibStopLvl` | float | `1.0` | not specified | min 0.0. Script guard (line 201): above the zone and the entry level |
| — | `fibStopBuf` | float | `1.0` | not specified | min 0.0 |
| — | `basketPips` | float | `4.0` | not specified | min -100.0. Used when `t1Mode` is Entry + N pips |
| — | `fibMinRR` | float | `0.0` | not specified | min 0.0. 0 = off |
| — | `fibMoveSL` | bool | `true` | not specified | — |
| — | `t1Mode` | string | `"Entry + N pips"` | not specified | one of: Entry + N pips; Own TP; Trade 2 target. Script guard (line 203): Trade 2 target needs `t2Mode` Beyond fib 0 |
| — | `t2Mode` | string | `"Same exit as trade 1"` | not specified | one of: Same exit as trade 1; Fixed TP; Trailing stop; Fixed TP + trailing stop; Beyond fib 0 |
| — | `t2BufPips` | float | `1.0` | not specified | min 0.0. Used by Beyond fib 0 |
| — | `t2TpPips` | float | `10.0` | not specified | min 0.1. Used by the Fixed TP modes |
| — | `trailPips` | float | `10.0` | not specified | min 0.1. Used by the trailing modes |
| — | `trailAfter` | int | `5` | not specified | min 0. Used by the trailing modes; minutes |
| — | `useRiskSize` | bool | `false` | not specified | — |
| — | `riskPct` | float | `0.5` | not specified | min 0.01. Used when `useRiskSize` |
| — | `t1RiskShare` | float | `50.0` | not specified | min 1.0, max 100.0. Used when `useRiskSize` |
| — | `maxUnits` | float | `1000000` | not specified | min 1.0. Used when `useRiskSize` |
| — | `maxDayLoss` | float | `0.0` | not specified | min 0.0. 0 = off |
| — | `stopAfterWin` | bool | `false` | not specified | — |
| — | `rsiLen` | int | `14` | not specified | min 1. Used when `needDiv`; bar count |
| — | `divPivLen` | int | `3` | not specified | min 1. Used when `needDiv`; bar count |
| — | `divLook` | int | `30` | not specified | min 1. Used when `needDiv`; bar count |
| — | `emaLen` | int | `200` | not specified | min 1. Used when an EMA filter is on; bar count |
| — | `emaSrc` | source | `close` | not specified | Used when an EMA filter is on |
| — | `divValid` | int | `30` | not specified | min 1. Used when `useDivFilt`; bar count |
| — | `dvLen` | int | `14` | not specified | min 1. Used when `useDivFilt`; bar count |
| — | `lbL` | int | `5` | not specified | min 1. Used when `useDivFilt`; bar count |
| — | `lbR` | int | `5` | not specified | min 1. Used when `useDivFilt`; bar count |
| — | `dvMax` | int | `60` | not specified | min 1. Used when `useDivFilt`; bar count |
| — | `dvMin` | int | `5` | not specified | min 1. Used when `useDivFilt`; bar count |
| — | `plotBull` | bool | `true` | not specified | Named like a display toggle, but feeds the `useDivFilt` signal |
| — | `plotHBull` | bool | `true` | not specified | Feeds the `useDivFilt` signal |
| — | `plotBear` | bool | `true` | not specified | Feeds the `useDivFilt` signal |
| — | `plotHBear` | bool | `true` | not specified | Feeds the `useDivFilt` signal |

## 3. Display-only inputs

No effect on orders or statistics.

| Config key | Pine input | Type | Pine default | Baseline value | Validation requirement |
|---|---|---|---|---|---|
| — | `showRange` | bool | `true` | not applicable | Display only |
| — | `showShade` | bool | `true` | not applicable | Display only |
| — | `showTrades` | bool | `true` | not applicable | Display only |
| — | `showSkips` | bool | `true` | not applicable | Display only |
| — | `showTable` | bool | `true` | not applicable | Display only |
| — | `tablePos` | string | `"Top Right"` | not applicable | one of: Top Right; Top Left; Bottom Right; Bottom Left. Display only |
| — | `hiColor` | color | `color.new(#2962ff, 0)` | not applicable | Display only |
| — | `loColor` | color | `color.new(#ff6d00, 0)` | not applicable | Display only |
| — | `winColor` | color | `color.new(color.green, 0)` | not applicable | Display only |
| — | `lossColor` | color | `color.new(color.red, 0)` | not applicable | Display only |
| — | `showFib` | bool | `true` | not applicable | Display only |
| — | `fibColor` | color | `color.new(#ffd600, 0)` | not applicable | Display only |
| — | `stopColor` | color | `color.new(#ff4fd8, 0)` | not applicable | Display only |
| — | `legColor` | color | `color.new(color.gray, 0)` | not applicable | Display only |
| — | `showEma` | bool | `true` | not applicable | Display only |
| — | `emaColor` | color | `color.new(color.yellow, 0)` | not applicable | Display only |
| — | `showDiv` | bool | `true` | not applicable | Display only |

## 4. Strategy Tester properties (set in `strategy()`, lines 38-43)

Not inputs, but TradingView's Properties tab can override them, so record
them with every run.

| Property | Script value |
|---|---|
| Initial capital | 10000 |
| Order size | 100000 units (entries also pass their own quantity) |
| Pyramiding | 2 |
| Fill orders on bar close | true |
| Recalculate on every tick | false |
| Commission | 0 |
| Slippage | not set (0) |
| Margin long / short | 1% / 1% |
