# 20-Pip Challenge Automation — Phase 1 Design: Repository Scaffold & Pine Source Audit

**Status:** Approved by project owner on 2026-12-16 ("yes go ahead").

## Intent and why

The project owner wants to automate a EURUSD trading strategy ("Tokyo Breakout +
Golden Zone + RSI Div + EMA200") to complete a 30-level, $50-starting compounding
"20-pip challenge". The full target platform (independent Pine/PineTS/MQL5 strategy
engines, an MQL5 execution EA, a Python supervisor, a risk engine, a database, a
React dashboard, and an event-driven backtester) is a multi-month build spanning 10
phases (see the attached master spec below, section 2.15). This document scopes
**only Phase 1**: stand up the monorepo and produce a complete, verifiable audit of
the user-supplied Pine source — with zero strategy logic, zero execution code, and
nothing live. Later phases depend on this audit being accurate and complete, since
the Pine script is the frozen behavioral reference that PineTS and native MQL5 must
match (master spec §2.4, §2.6, §2.17: "Do not invent missing rules or silently alter
the original Pine source").

## Goals

- A monorepo skeleton with room for the Phase 2+ components (Pine reference,
  PineTS engine, native MQL5 engine, MQL5 EA, Python supervisor, dashboard,
  backtester) without building any of them yet.
- The user-supplied Pine source imported verbatim and checksum-protected so any
  future accidental edit is caught.
- Architecture documentation capturing the decisions already made (master spec
  §2.2) so a future contributor doesn't have to re-derive them.
- A machine-validated baseline strategy configuration and 30-level challenge
  schedule configuration (master spec §2.5, §1.7, §1.8), including an explicit,
  tested reconciliation of the schedule's displayed values against the formula
  they appear to follow — surfacing rather than hiding mismatches (e.g. the
  Level 1 risk-money discrepancy flagged in master spec §3.2).
- A complete audit document covering every Pine input, state variable,
  calculation block, and order-submission path, mechanically checked for
  completeness against the source file.
- An unresolved-rule register seeded with the 8 open items the owner already
  flagged (master spec §3) plus anything new the audit/schedule work surfaces.

## Non-goals (this phase)

- No PineTS, native MQL5, EA, Python supervisor, risk engine, database, or
  dashboard implementation. Those are Phases 2–8.
- No resolving the 8 open architecture questions (account mode, live signal
  authority, Trade 2 timeframe, etc.) — they are tracked, not decided, here.
- No backtesting, no live or demo execution, no broker connectivity.

## Anti-goals (would make this phase a failure even if it "works")

- Silently editing or "cleaning up" the Pine source instead of importing it
  verbatim.
- Inventing a missing Pine rule or silently picking a formula for the
  challenge schedule's ambiguous columns without flagging the ambiguity.
- A config validator or audit doc that looks complete but was never checked
  against the actual source file (no placeholder/unverified claims — master
  spec §2.17).

## Constraints

- Pine source is frozen/verbatim; integrity is checksum-verified in CI-able
  test form, not just "eyeballed".
- All money math (challenge schedule) uses fixed-point/`Decimal`, never
  `float` (master spec §2.9).
- Every config's `live_trading` / execution-enabled field defaults to
  `false` (master spec §2.14).
- Directory layout must not need restructuring when Phase 2 (PineTS),
  Phase 3 (native MQL5), Phase 7 (EA + Python supervisor), and Phase 8
  (dashboard) start.

## Approach

There is one sensible way for this phase: scaffold directories per future
component, import and freeze the Pine source, write the docs, and build small
Python validation scripts/tests for the two machine-checkable artifacts
(strategy config, challenge schedule). This was presented to the project
owner as the Phase 1 scope and approved directly ("yes go ahead") without
alternatives to weigh — there's no meaningful second approach to scaffolding
work.

## Decisions already made (carried from the master spec, not reopened here)

See the table in master spec §2.2 below. Most relevant to this phase: EURUSD
only; architecture "C" (MQL5 EA executes, Python supervises); 30 challenge
levels starting at $50 with 30% profit target per level; Trade 2 entry mode
"Confirmed close in zone" (golden zone 0.500–0.618, entry level 0.560,
rejection candle required, min wick 50%); EMA200 and RSI-divergence Trade 1
filters OFF; Trade 2 RSI-divergence requirement and EMA filter OFF; live
trading disabled by default.

## What's left to the builder (this phase)

- Exact Markdown table layout/wording in the audit and architecture docs.
- Exact JSON Schema strictness (e.g. `additionalProperties: false` vs not) —
  default to strict.
- Exact CLI output format of the config validator, as long as it clearly
  reports PASS/FAIL per check.

## Open items this phase must register but not resolve

(Verbatim from the master spec, §3 — do not silently assume an answer to any
of these; file them in the unresolved-rule register.)

1. Risk interpretation: 30% risk label vs. displayed Risk Money/lot-size
   formulas need formula-level verification; keep target sizing and
   stop-based risk separate.
2. First level discrepancy: Level 1 Risk Money is $11.28 while 30% of $50 is
   $15.00.
3. 20-pip assumption: challenge manager must use realized net P&L, not
   assume every setup earns exactly 20 pips.
4. Account mode: does the MT5 account support hedging (independent Trade 1 +
   Trade 2 positions) or is it netting-only?
5. Trade 2 timeframe: evaluate confirmation on the 5-minute breakout chart or
   a separate 1-minute stream?
6. Pine source defaults: chart timeframe vs. breakout timeframe must be
   stated explicitly for execution.
7. Execution signal authority: TradingView alerts vs. native MQL5 engine as
   the live signal provider, after parity testing.
8. Live risk approval: the 30% challenge setting is a spreadsheet parameter,
   not permission to bypass stop-based risk/margin checks.

---

# Attached master spec (verbatim, as supplied by the project owner on 2026-12-16)

> The Pine source, originally "Appendix A" of this export, is reproduced in
> full in the section below. It will additionally be extracted byte-for-byte
> into `reference/pine/tokyo_breakout_golden_zone_v2.pine` during Phase 1
> execution; that extracted file, not this document, is the checksum-guarded
> frozen reference used by later phases.

## 1. Conversation transcript and decisions

### 1.1 Initial strategy performance screenshot

Instrument EURUSD, 5-minute timeframe, strategy "Tokyo Breakout + Golden Zone
+ RSI Div + EMA200", test period 23 Nov 2026 – 15 Dec 2026, net profit
+$5,770.45, 33 trades, win rate 72.73% (24 wins / 9 losses), max drawdown
~$1,107.91. User asked how many trades are needed to complete the 20-pip
challenge; the screenshot alone doesn't establish that — it depends on level
targets, sizing, per-trade realized pips, losses, costs, and whether actual
exits realize 20 net pips.

### 1.2 30-level challenge spreadsheet — first screenshot

Columns: Level, Starting Balance, Risk %, Risk Money, Profit goal, Pips, Lot
size, Ending balance, Completed checkbox. Initial balance $50.00, 30 levels,
risk % column 30%, profit target 30% of starting balance, pip target 20,
Level 30 ending balance $130,999.78. Each level's ending balance becomes the
next level's starting balance.

### 1.3 User clarified the target

"To reach 30 levels" — the objective is completing all 30 levels, not just
hitting one 20-pip target.

### 1.4 Strategy source shared in the conversation

Pine excerpt headed "Tokyo range breakout + golden-zone recovery trade | v2:
+ 200 EMA + RSI divergence" describing the Tokyo/Asian range, Trade 1
breakout entry/stop/target, Tokyo range-size filter, Trade 2 golden-zone
recovery entry, Fib 1/Fib 0 definitions, Trade 2 stop, configurable exits
after Trade 2 opens, combined risk sizing, daily safeguards, optional EMA200
filters, regular/hidden RSI divergence, and confirmed-pivot (non-repainting)
logic. The complete source was later supplied in full (see Appendix A below).

### 1.5 Automation architecture request

"I want to automate the strategy for this challenge."

### 1.6 Architecture and implementation decisions

Architecture: C. Markets: EURUSD only. Recovery: keep both trades. Source
code: user-provided complete Pine Script. Pine runner: both independently
maintained and tested. Execution: MQL5 EA executes orders. Supervision:
Python supervises. Deliverable requested: a detailed Claude Code
implementation blueprint (technical spec, interface contracts, DB schema,
config files, dev tasks).

### 1.7 Challenge spreadsheet — Part 1 (Levels 1–20)

| Level | Starting balance | Risk % | Risk money | Profit goal | Pips | Lot size | Ending balance |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | $50.00 | 30% | $11.28 | $15.00 | 20 | 0.08 | $65.00 |
| 2 | $65.00 | 30% | $15.00 | $19.50 | 20 | 0.10 | $84.50 |
| 3 | $84.50 | 30% | $19.50 | $25.35 | 20 | 0.13 | $109.85 |
| 4 | $109.85 | 30% | $25.35 | $32.96 | 20 | 0.16 | $142.81 |
| 5 | $142.81 | 30% | $32.96 | $42.84 | 20 | 0.21 | $185.65 |
| 6 | $185.65 | 30% | $42.84 | $55.69 | 20 | 0.28 | $241.34 |
| 7 | $241.34 | 30% | $55.69 | $72.40 | 20 | 0.36 | $313.74 |
| 8 | $313.74 | 30% | $72.40 | $94.12 | 20 | 0.47 | $407.87 |
| 9 | $407.87 | 30% | $94.12 | $122.36 | 20 | 0.61 | $530.22 |
| 10 | $530.22 | 30% | $122.36 | $159.07 | 20 | 0.80 | $689.29 |
| 11 | $689.29 | 30% | $159.07 | $206.79 | 20 | 1.03 | $896.08 |
| 12 | $896.08 | 30% | $206.79 | $268.82 | 20 | 1.34 | $1,164.90 |
| 13 | $1,164.90 | 30% | $268.82 | $349.47 | 20 | 1.75 | $1,514.38 |
| 14 | $1,514.38 | 30% | $349.47 | $454.31 | 20 | 2.27 | $1,968.69 |
| 15 | $1,968.69 | 30% | $454.31 | $590.61 | 20 | 2.95 | $2,559.29 |
| 16 | $2,559.29 | 30% | $590.61 | $767.79 | 20 | 3.84 | $3,327.08 |
| 17 | $3,327.08 | 30% | $767.79 | $998.12 | 20 | 4.99 | $4,325.21 |
| 18 | $4,325.21 | 30% | $998.12 | $1,297.56 | 20 | 6.49 | $5,622.77 |
| 19 | $5,622.77 | 30% | $1,297.56 | $1,686.83 | 20 | 8.43 | $7,309.60 |
| 20 | $7,309.60 | 30% | $1,686.83 | $2,192.88 | 20 | 10.96 | $9,502.48 |

### 1.8 Challenge spreadsheet — Part 2 (Levels 20–30)

| Level | Starting balance | Risk % | Risk money | Profit goal | Pips | Lot size | Ending balance |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 | $7,309.60 | 30% | $1,686.83 | $2,192.88 | 20 | 10.96 | $9,502.48 |
| 21 | $9,502.48 | 30% | $2,192.88 | $2,850.74 | 20 | 14.25 | $12,353.23 |
| 22 | $12,353.23 | 30% | $2,850.74 | $3,705.97 | 20 | 18.53 | $16,059.19 |
| 23 | $16,059.19 | 30% | $3,705.97 | $4,817.76 | 20 | 24.09 | $20,876.95 |
| 24 | $20,876.95 | 30% | $4,817.76 | $6,263.09 | 20 | 31.32 | $27,140.04 |
| 25 | $27,140.04 | 30% | $6,263.09 | $8,142.01 | 20 | 40.71 | $35,282.05 |
| 26 | $35,282.05 | 30% | $8,142.01 | $10,584.62 | 20 | 52.92 | $45,866.67 |
| 27 | $45,866.67 | 30% | $10,584.62 | $13,760.00 | 20 | 68.80 | $59,626.66 |
| 28 | $59,626.66 | 30% | $13,760.00 | $17,888.00 | 20 | 89.44 | $77,514.66 |
| 29 | $77,514.66 | 30% | $17,888.00 | $23,254.40 | 20 | 116.27 | $100,769.06 |
| 30 | $100,769.06 | 30% | $23,254.40 | $30,230.72 | 20 | 151.15 | $130,999.78 |

(Level 20 overlaps both screenshots and is listed once in config.)

### 1.9 Challenge calculation discussion

Apparent model: profit goal = starting balance × 30%; ending balance =
starting balance + profit goal; next level's starting balance = previous
ending balance; pip target assumption = 20; lot size ≈
`profit_goal / (20 * 10)` (≈$10/pip/standard lot for EURUSD in a
USD-denominated account). The Risk Money column matches 30% of starting
balance for later rows but Level 1 shows $11.28 instead of $15 — this and
the lot-size formula must be verified from original spreadsheet formulas,
not assumed. A profit-target-based lot size is **not** automatically a safe
risk-based lot size — the EA must independently validate risk and margin.

### 1.10 Full Pine Script uploaded

Complete source `Pasted text(4).txt`, 969 lines, Pine v5. Strategy title
"Tokyo Breakout + Golden Zone + RSI Div + EMA200", short title
"AsiaBO+ v2 final". Full implementation includes session/range logic, Trade
1, Trade 2, EMA200, RSI divergence, filters, exits, risk inputs, drawings,
and comparison table. Reproduced in full in Appendix A below.

### 1.11 Source audit findings recorded during the conversation

1. No `alert()`/`alertcondition()` calls exist in the source — a separate
   signal interface is needed for TradingView to send external signals.
2. Pine defaults (`useRiskSize=false`, `riskPct=0.5`, `qtyUnits=100000`) do
   not match the challenge's intended 30% settings and must not silently
   override challenge-level configuration.
3. Pine's risk sizing is price-distance × quantity; production MQL5 risk
   checks must use broker/account-currency math and real contract specs.
4. The challenge's 20-pip assumption and the Pine strategy's variable SL/TP
   are different concepts — don't assume every trade nets 20 pips.
5. Pine's confirmed Trade 2 mode requires reaching the zone/entry conditions
   and passing configured confirmation checks, not merely touching a fib
   level.

### 1.12 Initial automation settings selected by the user

Trade 2 entry: B (Confirmed close in zone). EMA200 Trade 1 breakout filter:
OFF. RSI divergence Trade 1 breakout filter: OFF. Confirmed-close mode
configured with: rejection candle required = true; minimum rejection wick =
50%; Trade 2 RSI divergence requirement = false; Trade 2 EMA filter = false;
golden zone 0.500–0.618; Trade 2 entry level 0.560. EMA200/RSI-divergence
calculations/visuals may remain; only their *filters* are disabled for this
baseline profile.

## 2. Consolidated project specification

### 2.1 Mission

Build a reliable automated EURUSD trading and challenge-management platform
implementing Tokyo Breakout + Golden Zone Recovery + RSI Divergence + EMA200:
manages the 30-level compounding challenge, calculates targets/lot-size
references, manages two-leg recovery setups, supervises risk, executes
through MT5, and records auditable performance. Correctness, risk controls,
deterministic execution, and recoverability take priority over speed of
development.

### 2.2 Confirmed project decisions

| Area | Decision |
|---|---|
| Architecture | C |
| Market | EURUSD only |
| Recovery | Keep both Trade 1 and Trade 2 |
| Strategy source | Complete Pine Script supplied by user |
| Pine runner | PineTS and independently maintained implementation/testing |
| Execution authority | MQL5 EA |
| Supervisor | Python |
| Challenge levels | 30 |
| Starting balance | $50 |
| Spreadsheet target | 30% profit per level |
| Spreadsheet pip assumption | 20 pips |
| Strategy Trade 2 entry | Confirmed close in zone |
| Trade 2 rejection candle | Required |
| Minimum rejection wick | 50% |
| EMA200 Trade 1 filter | Off |
| RSI divergence Trade 1 filter | Off |
| Trade 2 RSI divergence requirement | Off |
| Trade 2 EMA filter | Off |
| Live trading default | Disabled |

### 2.3 Architecture

1. TradingView Pine Script — reference strategy and chart/backtest
   implementation.
2. PineTS TypeScript runtime — independently maintained/tested
   Pine-compatible implementation.
3. Native MQL5 strategy engine — independently reproduces strategy
   calculations and signals.
4. MQL5 Expert Advisor — sole broker-order execution authority.
5. Python FastAPI supervisor — validates signals, manages challenge levels,
   coordinates risk, supervises the EA, reconciles broker state.
6. SQLite database — persistent state, events, trades, levels, commands,
   audit history.
7. React + TypeScript dashboard — challenge progress, positions,
   performance, risk, system health.
8. Python event-driven backtesting engine — historical simulation and
   statistical analysis.

Only one strategy signal provider may be active for execution on an account
at a time; others may run in shadow/comparison mode. MQL5 is the only
component permitted to send broker orders. Python validates and authorizes
commands. TradingView and PineTS do not execute broker orders.

### 2.4 Strategy requirements

Preserve and implement the complete uploaded Pine Script logic: UTC session
tracking; Asian/Tokyo range calculation and filters; confirmed 5-minute
breakout detection; Trade 1 entry/stop/target; EMA200; regular/hidden RSI
divergence; confirmed RSI pivot detection; pre-breakout swing
identification; Fibonacci golden zone; Trade 2 confirmed-close entry;
rejection wick confirmation; Trade 2 stop; basket/configurable exits; daily
trading restrictions; end-of-day closure; spread/commission modelling;
strategy statistics/comparison logic. Do not invent missing rules or
silently alter the original Pine source; document and test any porting
changes.

### 2.5 Baseline strategy profile

```json
{
  "strategy": {
    "name": "Tokyo Breakout Golden Zone",
    "symbol": "EURUSD",
    "version": "1.0",
    "timeframe": "5m",
    "timezone": "UTC",
    "trade_1": {
      "enabled": true,
      "breakout_confirmation": "closed_candle",
      "ema200_filter": false,
      "rsi_divergence_filter": false
    },
    "trade_2": {
      "enabled": true,
      "entry_mode": "confirmed_close_in_zone",
      "golden_zone_low": 0.500,
      "golden_zone_high": 0.618,
      "entry_level": 0.560,
      "require_rejection": true,
      "minimum_rejection_wick_percent": 50,
      "require_rsi_divergence": false,
      "ema_filter": false,
      "maximum_recovery_entries": 1
    },
    "execution": {
      "platform": "MT5",
      "executor": "MQL5",
      "supervisor": "Python",
      "live_trading": false,
      "max_concurrent_setups": 1
    }
  }
}
```

Challenge settings are a separate configuration object and must not be
merged into or confused with the strategy's native exit/risk settings.

### 2.6 Strategy parity

Maintain three independently tested strategy implementations (Pine, PineTS,
native MQL5). Build shared historical test fixtures and compare: session
boundaries; range high/low; breakout direction/bar; EMA values; RSI values;
divergence signals; swing points; Fibonacci levels; Trade 1/2 signals;
SL/TP values; basket exits. Produce discrepancy reports; do not declare
parity from matching total backtest profit alone. TradingView is the
reference for Pine behavior; PineTS compatibility must be verified per
function used; MQL5 must reproduce the defined rules independently.

### 2.7 Execution authority and EA responsibilities

MQL5 EA is the only broker execution authority. Responsibilities: validate
symbol/account/permissions/spread/volume/stops/margin; execute orders;
report actual fills; manage both positions and basket exits; modify stops;
handle partial closes if enabled; persist recovery state; reconcile broker
positions; prevent duplicate orders; report execution errors and heartbeat.
Use command IDs and idempotency keys — a lost response must never cause a
duplicate order. Distinguish accepted orders from confirmed broker fills.
Support hedging accounts for independently managed Trade 1/Trade 2
positions; detect netting accounts and reject unsupported independent-leg
execution.

### 2.8 Python supervisor

Modules: strategy source router; signal normalizer; challenge manager;
level manager; risk calculator; lot-size calculator; recovery coordinator;
basket supervisor; execution gateway; broker reconciliation; daily limits;
persistent state manager; audit logger; performance analytics. Python must
reconcile actual MT5 balance/equity/positions/orders/deals — the broker is
the source of truth. Never advance a level from floating profit; level
progression must be transactional and based on reconciled realized net P&L.

### 2.9 Risk engine

The spreadsheet's lot schedule is a reference, not permission to bypass
stop-based risk validation. Calculate: challenge target-based lot reference;
stop-based lot size; Trade 1/Trade 2 risk; combined worst-case risk; spread,
commission, and slippage reserves; margin requirements. Use broker-specific
account-currency calculations; recalculate combined exposure after every
stop modification. Do not allow a recovery entry if combined exposure
breaches the configured risk budget; account for gaps/slippage exceeding
planned stops. Use decimal/fixed-point math for money; round volume down to
broker-supported increments. The Risk Money column's exact relationship to
its first row must be verified from original spreadsheet formulas, not
inferred.

### 2.10 Database

SQLite + SQLAlchemy + Alembic initially, schema portable to PostgreSQL.
Entities: accounts, strategies, strategy_versions, strategy_configs,
challenges, challenge_levels, setups, signals, trades, orders,
execution_commands, execution_events, daily_statistics, risk_snapshots,
engine_comparisons, audit_logs. UTC timestamps; immutable execution history;
DB transactions for level completion and challenge progression.

### 2.11 API contracts

Versioned FastAPI endpoints: `POST /api/v1/signals`,
`GET /api/v1/ea/commands`, `POST /api/v1/ea/commands/{id}/ack`,
`POST /api/v1/ea/events`, `GET /api/v1/ea/heartbeat`,
`GET /api/v1/challenge`, `GET /api/v1/challenge/levels`,
`GET /api/v1/trades`, `GET /api/v1/performance`,
`POST /api/v1/control/pause`, `POST /api/v1/control/resume`,
`POST /api/v1/control/kill-switch`. Validate every request; authenticate all
writes; idempotency keys; expire stale commands; require command ack; never
expose trading credentials; start authenticated local-only.

Suggested normalized signal event:

```json
{
  "event_id": "uuid",
  "source_engine": "tradingview",
  "strategy_id": "tokyo_golden_zone_eurusd",
  "strategy_version": "1.0",
  "symbol": "EURUSD",
  "timeframe": "5m",
  "event_type": "trade1_breakout",
  "direction": "buy",
  "bar_time_utc": "ISO-8601",
  "bar_confirmed": true,
  "reference_price": 1.10000,
  "metadata": {}
}
```

This is a proposed interface, not an existing Pine alert — the supplied Pine
source has no alert calls; a documented alert adapter or the native engine
(post-parity) must be the execution signal source.

Suggested normalized EA command:

```json
{
  "command_id": "uuid",
  "idempotency_key": "uuid",
  "account_id": "configured-account-id",
  "symbol": "EURUSD",
  "action": "open_or_modify_or_close",
  "setup_id": "uuid",
  "leg": "trade1_or_trade2",
  "direction": "buy_or_sell",
  "volume": 0.01,
  "stop_loss": 1.09500,
  "take_profit": 1.10500,
  "created_at_utc": "ISO-8601",
  "expires_at_utc": "ISO-8601"
}
```

Exact field validation and action variants to be finalized with the MQL5
transport implementation.

### 2.12 Dashboard

Views: overview; challenge progression; open positions; basket manager;
strategy settings; trade history; performance analytics; risk monitor;
strategy-engine comparison; execution logs; system health; emergency
controls. Production values must come from reconciled backend/broker data,
never fabricated placeholders.

### 2.13 Backtesting

Event-driven historical simulator supporting bid/ask, spread, commission,
swap, slippage, execution delays, intrabar stop/target ordering, pending
orders, partial closes, basket management, recovery entries, daily limits.
Test EURUSD history; proposed split 2010–2020 in-sample / 2020–2026
out-of-sample, subject to available/validated data. Add walk-forward
testing, Monte Carlo simulation, parameter sensitivity, higher-cost
scenarios, consecutive-loss analysis, max drawdown, challenge completion
probability, risk-of-ruin analysis. Do not fabricate results or use
lookahead.

### 2.14 Safety requirements

Live execution disabled by default; explicit approval required to enable.
Emergency kill switch; daily loss protection; equity mismatch protection;
duplicate command protection; unknown position detection; broker disconnect
detection; restart recovery; max execution-error threshold; manual
pause/resume; persistent audit logs. Kill switch stops new entries
immediately; existing-position management stays available unless the user
explicitly requests emergency liquidation. Never automatically increase risk
to recover losses; never automatically promote an untested strategy to
production.

### 2.15 Development workflow and tasks

- **Phase 1 — Repository and source audit:** monorepo + dev environment;
  architecture docs; config validation; import/checksum Pine source;
  document every input/state var/calculation/order path; unresolved-rule
  register. *(This document's scope.)*
- **Phase 2 — PineTS implementation:** audit PineTS compatibility; build the
  TS engine; deterministic fixtures; compare vs. TradingView.
- **Phase 3 — Native MQL5 strategy:** session/range, breakout, swing/fib,
  confirmed-close Trade 2, exits/daily rules; compare vs. Pine fixtures.
- **Phase 4 — Parity framework:** event-level comparison; mismatch reports;
  shadow mode for non-active engines.
- **Phase 5 — Challenge manager:** import the 30-level schedule; target/
  ending-balance calculations; lot reference calc; level state machine;
  reconciled realized net P&L required to complete a level; persist every
  transition.
- **Phase 6 — Risk and recovery manager:** account-currency stop risk;
  combined Trade 1+2 exposure; validate recovery stop/basket modifications;
  one recovery leg per setup; reject unsafe/unsupported volumes.
- **Phase 7 — Execution EA and Python supervisor:** authenticated transport;
  command polling; idempotency; acks/events; broker reconciliation; restart
  recovery; kill switch.
- **Phase 8 — Database, API, dashboard:** SQLAlchemy models + Alembic;
  API contracts; live state updates; challenge/risk dashboard.
- **Phase 9 — Backtesting and validation:** realistic costs/execution
  modelling; historical/walk-forward/Monte Carlo tests; MT5 Strategy Tester;
  demo forward testing; reconcile EA deals against DB events.
- **Phase 10 — Deployment readiness:** install instructions; config/secrets
  guidance; restart/recovery procedures; operational runbook; live mode
  stays disabled until explicit approval.

### 2.16 Definition of completion (whole project)

Complete only when all three strategy implementations are validated;
signal discrepancies are documented; the challenge manager supports all 30
levels; combined risk is enforced; both recovery positions are managed
correctly; MT5 execution is reliable; restart recovery works; DB reconciles
with broker history; dashboard matches backend; historical tests are
reproducible; demo forward testing passed; deployment/recovery docs exist.

### 2.17 Instructions to Claude Code

Work autonomously within approved scope. Inspect the repo first; don't
overwrite working code without review; don't invent missing Pine source; if
a required strategy rule is unknown, mark it unresolved and ask; no
placeholder implementations in production modules; don't claim a feature is
complete without tests; don't enable live trading; the user is the final
authority for strategy promotion and live deployment. **First task:** create
repository structure, dev environment, architecture documentation,
configuration validation, and a source-audit framework; then audit the
complete Pine source before implementing strategy logic.

## 3. Important open items — do not silently assume

See "Open items this phase must register but not resolve" above — verbatim
duplicate of this section is omitted here to avoid repetition; both lists
are identical.

## Appendix A — Complete user-supplied Pine Script

Original uploaded filename: `Pasted text(4).txt`. Source length: 969 lines.
Source version: Pine Script v5. Included verbatim; no strategy logic
intentionally changed.

```pine
// Tokyo range breakout + golden-zone recovery trade  |  v2: + 200 EMA + RSI divergence
// - Range   = high/low of the selected session (default: Asian session 00:00-07:00 UTC). Tokyo session is also selectable.
// - Trade 1 = first candle that CLOSES outside the range (default: a 5m candle), filled at that close.
//             SL = half the range in pips, rounded up. TP = 2 x SL (1:2). Fixed pips selectable.
// - Filter  = skip the day if the Tokyo session range is >= N pips (default 45)
// - Trade 2 = recovery trade, only when price reverses against trade 1 into the golden zone.
//             Fib 1 = the last swing low (buys) / swing high (sells) before the breakout, where the
//             breakout leg started. Fib 0 = furthest point reached toward the TP of trade 1,
//             recalculated after every closed candle. While trade 1 is open a limit order waits
//             in the golden zone (default: at the 0.56 level) on the losing side of trade 1,
//             so trade 2 opens the moment price comes back into the zone. It does not open just because
//             trade 1 dips into a loss, and never while price keeps moving toward the TP.
//             Stop at the 1.0 level (fib 1) plus buffer.
// - Exits once trade 2 is open (settings group "Exits after trade 2 opens"):
//             trade 1 = entry + N pips (0 = breakeven, 1 / -1 = 1 pip profit / loss) or its own TP.
//             trade 2 = same exit as trade 1, a fixed TP, a trailing stop that starts X minutes after
//             trade 2 opens, or a fixed TP plus that trailing stop.
//             Default: both trades close together at trade 1 entry + 4 pips.
// Everything is decided on confirmed (closed) bars: no lookahead, no repainting.
//
// Trade 2 entry "Confirmed close in zone": instead of a limit order, trade 2 enters at the CLOSE of a candle that
//   reached the golden zone and (optionally) shows a rejection wick and/or a confirmed RSI divergence.
// Risk sizing: trade 1 + trade 2 together risk at most X% of equity.
// Daily safeguards: max daily loss, stop after a winning day, min Tokyo range.
//
// NEW IN v2 (from the AsiaBO+ script):
// - 200 EMA drawn on the chart (group "200 EMA").
//     * Optional trade 1 trend filter: Buy only when the breakout candle closes ABOVE the EMA, Sell only BELOW.
//     * Optional trade 2 filter: same rule applied when the golden-zone order is armed (default off).
// - RSI divergence (regular + hidden, bullish + bearish) drawn on the price chart (group "RSI Divergence (chart + trade 1 filter)").
//     * Optional trade 1 filter: Buy needs a bullish divergence, Sell a bearish one, confirmed within the last N bars.
//     * A divergence is only flagged once its RSI pivot is confirmed (lbR bars later), so it never repaints.
//     * Separate from the trade 2 "Require RSI divergence" option (group "Trade 2 entry confirmation"), which is unchanged.
// - The comparison table's "Filtered" column counts trades that pass every enabled filter (Tokyo + EMA + divergence).
// RSI divergence is calculated on the chart timeframe (use the 1m chart to match the video's 1-minute entries).

//@version=5
strategy("Tokyo Breakout + Golden Zone + RSI Div + EMA200", shorttitle="AsiaBO+ v2 final", overlay=true,
     initial_capital=10000, default_qty_type=strategy.fixed, default_qty_value=100000,
     pyramiding=2, process_orders_on_close=true, calc_on_every_tick=false,
     commission_type=strategy.commission.cash_per_order, commission_value=0,
     margin_long=1, margin_short=1,
     max_boxes_count=500, max_lines_count=500, max_labels_count=500)

// ============================================================================
// INPUTS
// ============================================================================
G1 = "Sessions"
tzS         = input.string("UTC", "Session timezone", group=G1)
rangeSrc    = input.string("Asian session", "Breakout range from", options=["Tokyo session", "Asian session"],
     group=G1, tooltip="The video draws the range around the Tokyo session.")
tokyoSess   = input.session("0000-0700", "Tokyo session", group=G1)
asiaSess    = input.session("0000-0700", "Asian session", group=G1)
entrySess   = input.session("0700-1600", "Entry window", group=G1,
     tooltip="Trade 1 and trade 2 are only opened inside this window, after the range session has ended.")
bkTfMin     = input.int(5, "Breakout candle timeframe (minutes, 0 = chart)", minval=0, group=G1,
     tooltip="The range break must be confirmed by the close of a candle this size. Use a chart timeframe that divides it.")

G2 = "Trade 1 (breakout)"
slMode      = input.string("Half range", "Stop / target", options=["Half range", "Fixed pips"], group=G2,
     tooltip="Half range (video): SL = half the range in pips, rounded up. TP = SL x reward:risk.")
rrTarget    = input.float(2.0, "Reward:risk (half-range mode)", minval=0.1, step=0.1, group=G2)
slPips      = input.float(17.5, "Stop loss (fixed pips)", minval=0.1, step=0.5, group=G2)
tpPips      = input.float(21.0, "Take profit (fixed pips)", minval=0.1, step=0.5, group=G2)
qtyUnits    = input.float(100000, "Position size (units)", minval=1, group=G2,
     tooltip="100000 units = 1 standard lot on a forex pair. Trade 2 uses the same size.")
maxTrades   = input.int(1, "Max breakouts per day", minval=1, group=G2)
allowLong   = input.bool(true, "Allow Buy", group=G2)
allowShort  = input.bool(true, "Allow Sell", group=G2)
monFriOnly  = input.bool(true, "Trade Monday-Friday only", group=G2)
useTimeExit = input.bool(true, "Close open trades at end of day", group=G2,
     tooltip="Closes any trade still open at the hour below, or when a new day starts.")
closeHour   = input.int(23, "End-of-day close hour", minval=0, maxval=23, group=G2)
pipOverride = input.float(0.0, "Pip size override (0 = auto)", minval=0.0, step=0.0001, group=G2,
     tooltip="Auto: 5-digit and 3-digit symbols use 10 x mintick. Set manually for gold, indices, etc.")

G3 = "Tokyo range filter"
useTokyo    = input.bool(true, "Enable Tokyo range filter", group=G3,
     tooltip="ON: skip the breakout if the Tokyo range is not below the limit. The table shows both results.")
tokyoMax    = input.float(45.0, "Max Tokyo range (pips)", minval=1.0, step=1.0, group=G3)
tokyoMin    = input.float(0.0, "Min Tokyo range (pips, 0 = off)", minval=0.0, step=1.0, group=G3)
needTkDone  = input.bool(false, "Require Tokyo session to be finished", group=G3,
     tooltip="ON: breakouts that happen while Tokyo is still running are skipped.")

G4 = "Costs"
spreadPips  = input.float(1.0, "Spread (pips per trade)", minval=0.0, step=0.1, group=G4)
commPips    = input.float(0.0, "Commission (pips per round turn)", minval=0.0, step=0.1, group=G4,
     tooltip="Used in the table. For the Strategy Tester, set Commission in Properties.")

G5 = "Display"
showRange   = input.bool(true, "Show range high / low", group=G5)
showShade   = input.bool(true, "Shade range session", group=G5)
showTrades  = input.bool(true, "Draw every trade (SL / TP boxes + result)", group=G5)
showSkips   = input.bool(true, "Mark breakouts skipped by the filters", group=G5)
showTable   = input.bool(true, "Show comparison table", group=G5)
tablePos    = input.string("Top Right", "Table position",
     options=["Top Right", "Top Left", "Bottom Right", "Bottom Left"], group=G5)
hiColor     = input.color(color.new(#2962ff, 0), "Range high color", group=G5)
loColor     = input.color(color.new(#ff6d00, 0), "Range low color", group=G5)
winColor    = input.color(color.new(color.green, 0), "Win color", group=G5)
lossColor   = input.color(color.new(color.red, 0), "Loss color", group=G5)

G6 = "Trade 2 (recovery from the golden zone)"
useFib      = input.bool(true, "Enable trade 2", group=G6,
     tooltip="While trade 1 is open, a limit order waits in the golden zone on the losing side of trade 1.")
swingLen    = input.int(10, "Swing strength (bars each side)", minval=1, group=G6,
     tooltip="Fib 1 = last swing low (buys) / high (sells) before the breakout: lower / higher than this many bars each side.")
fibZoneLo   = input.float(0.5, "Golden zone from", minval=0.0, maxval=1.0, step=0.001, group=G6)
fibZoneHi   = input.float(0.618, "Golden zone to", minval=0.0, maxval=1.0, step=0.001, group=G6)
fibEntryLvl = input.float(0.56, "Trade 2 entry (fib level of the limit order)", minval=0.0, maxval=1.0, step=0.001,
     group=G6, tooltip="0.5 = trade 2 opens as soon as price enters the golden zone. 0.618 = deeper in the zone.")
fibEntryTol = input.float(0.0, "Trade 2 entry tolerance (pips)", minval=0.0, step=0.1, group=G6,
     tooltip="Fill trade 2 when price gets this close to the entry level. 0 = only when price reaches it.")
fibStopLvl  = input.float(1.0, "Trade 2 stop at fib level", minval=0.0, step=0.001, group=G6,
     tooltip="Trade 2 stop = this level + buffer.")
fibStopBuf  = input.float(1.0, "Stop buffer (pips)", minval=0.0, step=0.5, group=G6)
basketPips  = input.float(4.0, "Trade 1 target once trade 2 opens (N pips)", minval=-100.0, step=0.5, group=G6,
     tooltip="Used when Trade 1 exit = Entry + N pips. 0 = breakeven, 1 = 1 pip profit, -1 = 1 pip loss.")
fibMinRR    = input.float(0.0, "Min reward:risk for trade 2 (0 = off)", minval=0.0, step=0.1, group=G6)
fibMoveSL   = input.bool(true, "Move trade 1 SL to the trade 2 stop", group=G6,
     tooltip="Widen the trade 1 stop to the trade 2 stop (never tighter), so trade 1 is still open at the zone.")
showFib     = input.bool(true, "Draw the fib (levels, golden zone, trade 2 stop)", group=G6)
fibColor    = input.color(color.new(#ffd600, 0), "Golden zone color", group=G6)
stopColor   = input.color(color.new(#ff4fd8, 0), "Trade 2 stop line color", group=G6)
legColor    = input.color(color.new(color.gray, 0), "Fib 0 / 1 and swing line color", group=G6)

G7 = "Exits after trade 2 opens"
t1Mode      = input.string("Entry + N pips", "Trade 1 exit", options=["Entry + N pips", "Own TP", "Trade 2 target"], group=G7,
     tooltip="Entry + N pips: N is set in the Trade 2 group (0 = breakeven). Own TP: trade 1 keeps its original TP. Trade 2 target: trade 1 moves to the same target as trade 2 (needs Trade 2 exit = Beyond fib 0).")
t2Mode      = input.string("Same exit as trade 1", "Trade 2 exit",
     options=["Same exit as trade 1", "Fixed TP", "Trailing stop", "Fixed TP + trailing stop", "Beyond fib 0"], group=G7,
     tooltip="Beyond fib 0: target just past the previous high (buys) / low (sells) where the breakout leg ended, as in the video.")
t2BufPips   = input.float(1.0, "Beyond fib 0: buffer (pips)", minval=0.0, step=0.5, group=G7)
t2TpPips    = input.float(10.0, "Trade 2 fixed TP (pips)", minval=0.1, step=0.5, group=G7,
     tooltip="Used by the Fixed TP modes: e.g. 1, 10 or 20 pips from the trade 2 entry.")
trailPips   = input.float(10.0, "Trailing stop distance (pips)", minval=0.1, step=0.5, group=G7)
trailAfter  = input.int(5, "Start trailing after (minutes)", minval=0, group=G7,
     tooltip="The trailing stop starts this many minutes after trade 2 opens. Until then trade 2 keeps its normal stop.")

G8 = "Risk and daily limits"
useRiskSize = input.bool(false, "Size trades by risk %", group=G8,
     tooltip="ON: position sizes come from the risk budget below instead of the fixed size. Money risk = price distance x units, so it is exact for pairs quoted in the account currency (e.g. EURUSD in USD) and approximate otherwise. Check with your broker's calculator.")
riskPct     = input.float(0.5, "Risk per setup (% of equity, trade 1 + trade 2 together)", minval=0.01, step=0.05, group=G8)
t1RiskShare = input.float(50.0, "Share of the budget used by trade 1 (%)", minval=1.0, maxval=100.0, step=5.0, group=G8,
     tooltip="Trade 1 is sized so that its ORIGINAL stop uses this share of the budget. Its stop is widened later (see 'Move trade 1 SL'), so leave room. Trade 2 gets whatever risk is left, and is skipped when nothing is left.")
maxUnits    = input.float(1000000, "Max units per trade", minval=1.0, group=G8)
maxDayLoss  = input.float(0.0, "Max daily loss (net pips, 0 = off)", minval=0.0, step=1.0, group=G8,
     tooltip="No new breakout or trade 2 after the closed trades of the day lose this many pips.")
stopAfterWin = input.bool(false, "Stop trading for the day after a profitable day", group=G8)

G9 = "Trade 2 entry confirmation"
t2Entry     = input.string("Limit in zone", "Trade 2 entry", options=["Limit in zone", "Confirmed close in zone"], group=G9,
     tooltip="Limit in zone: a limit order fills the moment price reaches the entry level. Confirmed close in zone: trade 2 enters at the CLOSE of a candle that reached the entry level and passes the filters below. Use this mode on the 1-minute chart to match the video.")
needRej     = input.bool(true, "Require rejection candle", group=G9,
     tooltip="Buys: a lower wick of at least the % below and a bullish close. Sells: upper wick and bearish close. Only used by Confirmed close in zone.")
wickMin     = input.float(50.0, "Min rejection wick (% of candle range)", minval=0.0, maxval=100.0, step=5.0, group=G9)
needDiv     = input.bool(false, "Require RSI divergence", group=G9,
     tooltip="Buys need a confirmed bullish divergence (lower/equal price low, higher RSI low) formed after the breakout; sells need a bearish one. Only used by Confirmed close in zone.")
rsiLen      = input.int(14, "RSI length", minval=1, group=G9)
divPivLen   = input.int(3, "RSI pivot strength (bars each side)", minval=1, group=G9,
     tooltip="A pivot is only known this many bars after it formed, so the divergence signal appears with that delay (no repainting).")
divLook     = input.int(30, "Divergence stays valid for (bars after it is confirmed)", minval=1, group=G9)

// ---- NEW: 200 EMA ----
G10 = "200 EMA"
showEma     = input.bool(true, "Show EMA", group=G10)
emaLen      = input.int(200, "EMA length", minval=1, group=G10)
emaSrc      = input.source(close, "EMA source", group=G10)
useEmaFilt  = input.bool(false, "Trade 1 filter: Buy above EMA / Sell below EMA", group=G10,
     tooltip="ON: a breakout is only taken when the breakout candle closes on the trend side of the EMA.")
useEmaT2    = input.bool(false, "Trade 2 filter: only arm the golden-zone order on the trend side", group=G10,
     tooltip="ON: trade 2 buys are only armed while the close is above the EMA, trade 2 sells only while it is below. Off by default because trade 2 is a pullback trade and often sits on the other side of the EMA.")
emaColor    = input.color(color.new(color.yellow, 0), "EMA color", group=G10)

// ---- NEW: RSI divergence drawn on price (+ optional trade 1 filter) ----
G11 = "RSI Divergence (chart + trade 1 filter)"
showDiv     = input.bool(true, "Show divergence labels on chart", group=G11)
useDivFilt  = input.bool(false, "Trade 1 filter: require RSI divergence before the breakout", group=G11,
     tooltip="Buy needs a recent bullish divergence (regular or hidden), Sell needs a recent bearish divergence.")
divValid    = input.int(30, "Divergence valid for (bars)", minval=1, group=G11,
     tooltip="How many bars after it is confirmed a divergence signal stays valid for the filter.")
dvLen       = input.int(14, "RSI length", minval=1, group=G11)
lbL         = input.int(5, "Pivot lookback left", minval=1, group=G11)
lbR         = input.int(5, "Pivot lookback right", minval=1, group=G11,
     tooltip="The signal is only known this many bars after the pivot, so it never repaints.")
dvMax       = input.int(60, "Max bars between pivots", minval=1, group=G11)
dvMin       = input.int(5, "Min bars between pivots", minval=1, group=G11)
plotBull    = input.bool(true, "Regular bullish", group=G11)
plotHBull   = input.bool(true, "Hidden bullish", group=G11)
plotBear    = input.bool(true, "Regular bearish", group=G11)
plotHBear   = input.bool(true, "Hidden bearish", group=G11)

bool confMode = t2Entry == "Confirmed close in zone"
bool useTrail = t2Mode == "Trailing stop" or t2Mode == "Fixed TP + trailing stop"

if not timeframe.isintraday
    runtime.error("Use an intraday timeframe. 1m matches the video entries; 15m works too.")
if useFib and swingLen > 50
    runtime.error("Swing strength is " + str.tostring(swingLen) + ", far too high (an old setting carried over?). " +
         "Set it to 5, or use Settings > Defaults > Reset settings.")
if useFib and (fibZoneLo > fibZoneHi or fibZoneHi >= fibStopLvl or fibEntryLvl >= fibStopLvl)
    runtime.error("Trade 2 inputs: the golden zone and the entry level must be below the trade 2 stop level.")
if useFib and t1Mode == "Trade 2 target" and t2Mode != "Beyond fib 0"
    runtime.error("Trade 1 exit = Trade 2 target needs Trade 2 exit = Beyond fib 0.")

// ============================================================================
// PIP SIZE AND COSTS
// ============================================================================
float tickInv = math.round(1.0 / syminfo.mintick)
float autoPip = (tickInv == 100000 or tickInv == 1000) ? syminfo.mintick * 10 : syminfo.mintick
float pip     = pipOverride > 0 ? pipOverride : autoPip
float costPips = spreadPips + commPips

// ============================================================================
// 200 EMA
// ============================================================================
float ema200 = ta.ema(emaSrc, emaLen)
plot(showEma ? ema200 : na, "EMA", color=emaColor, linewidth=2)

// ============================================================================
// RSI DIVERGENCE ON PRICE (regular + hidden). Pivots of the RSI are confirmed lbR bars later, so
// the signal is only flagged once it is known: no lookahead, no repainting.
// ============================================================================
float osc = ta.rsi(close, dvLen)
bool plFound = not na(ta.pivotlow(osc, lbL, lbR))
bool phFound = not na(ta.pivothigh(osc, lbL, lbR))

int bsPL = ta.barssince(plFound[1])
int bsPH = ta.barssince(phFound[1])
bool inRangePL = bsPL >= dvMin and bsPL <= dvMax
bool inRangePH = bsPH >= dvMin and bsPH <= dvMax

float prevPLosc  = ta.valuewhen(plFound, osc[lbR], 1)
float prevPLlow  = ta.valuewhen(plFound, low[lbR], 1)
float prevPHosc  = ta.valuewhen(phFound, osc[lbR], 1)
float prevPHhigh = ta.valuewhen(phFound, high[lbR], 1)

bool bullCond  = plotBull  and plFound and osc[lbR] > prevPLosc and inRangePL and low[lbR]  < prevPLlow
bool hBullCond = plotHBull and plFound and osc[lbR] < prevPLosc and inRangePL and low[lbR]  > prevPLlow
bool bearCond  = plotBear  and phFound and osc[lbR] < prevPHosc and inRangePH and high[lbR] > prevPHhigh
bool hBearCond = plotHBear and phFound and osc[lbR] > prevPHosc and inRangePH and high[lbR] < prevPHhigh

// bar where the signal became known
var int lastBullBar = na
var int lastBearBar = na
if bullCond or hBullCond
    lastBullBar := bar_index
if bearCond or hBearCond
    lastBearBar := bar_index

if showDiv
    if bullCond
        label.new(bar_index - lbR, low[lbR], "Bull", style=label.style_label_up, color=color.new(color.green, 0), textcolor=color.white, size=size.tiny)
    if hBullCond
        label.new(bar_index - lbR, low[lbR], "H Bull", style=label.style_label_up, color=color.new(color.green, 40), textcolor=color.white, size=size.tiny)
    if bearCond
        label.new(bar_index - lbR, high[lbR], "Bear", style=label.style_label_down, color=color.new(color.red, 0), textcolor=color.white, size=size.tiny)
    if hBearCond
        label.new(bar_index - lbR, high[lbR], "H Bear", style=label.style_label_down, color=color.new(color.red, 40), textcolor=color.white, size=size.tiny)

bool bullDivRecent = not na(lastBullBar) and (bar_index - lastBullBar) <= divValid
bool bearDivRecent = not na(lastBearBar) and (bar_index - lastBearBar) <= divValid

// ============================================================================
// SESSION TRACKING (all values come from closed bars)
// aHigh / aLow = the breakout range (Tokyo or Asian session, see inputs)
// ============================================================================
string rangeSess = rangeSrc == "Tokyo session" ? tokyoSess : asiaSess
bool inRange  = not na(time(timeframe.period, rangeSess, tzS))
bool rangeNew = inRange and not inRange[1]

var float aHigh = na
var float aLow  = na
var int   rangeTime = na
var bool  rangeReady = false
var int   tradesToday = 0
var float dayNet = 0.0      // net pips of trades closed since the range session started

if rangeNew
    aHigh := high
    aLow := low
    rangeTime := time
    rangeReady := false
    tradesToday := 0
    dayNet := 0.0
else if inRange
    aHigh := math.max(aHigh, high)
    aLow  := math.min(aLow, low)

if not inRange and inRange[1] and not na(aHigh)
    rangeReady := true

bool rangeFresh = rangeReady and not na(rangeTime) and (time - rangeTime) < 86400000

bool inTk  = not na(time(timeframe.period, tokyoSess, tzS))
bool tkNew = inTk and not inTk[1]
var float tkHigh = na
var float tkLow  = na
var int   tkTime = na
var bool  tkFinished = false

if tkNew
    tkHigh := high
    tkLow := low
    tkTime := time
    tkFinished := false
else if inTk
    tkHigh := math.max(tkHigh, high)
    tkLow  := math.min(tkLow, low)
if not inTk and inTk[1]
    tkFinished := true

bool  tkValid   = not na(tkTime) and (time - tkTime) < 86400000
float tkRngPips = tkValid ? (tkHigh - tkLow) / pip : na

int  dow       = dayofweek(time, tzS)
bool wkdayOk   = not monFriOnly or (dow != dayofweek.saturday and dow != dayofweek.sunday)
bool inEntryWin = not na(time(timeframe.period, entrySess, tzS))

// a breakout is only confirmed by the close of a breakout-timeframe candle
int   bkBars  = bkTfMin > 0 ? math.max(1, math.round(bkTfMin * 60 / timeframe.in_seconds())) : 1
bool  bkClose = bkTfMin <= 0 ? true : time_close % (bkTfMin * 60000) == 0
float bkHi    = ta.highest(high, bkBars)
float bkLo    = ta.lowest(low, bkBars)
int   bkHiOff = ta.highestbars(high, bkBars)
int   bkLoOff = ta.lowestbars(low, bkBars)

// where the breakout leg started (fib 1): the last swing low / high (a pivot with swingLen bars on
// each side), or any lower low / higher high made after it
float pivLo = ta.pivotlow(low, swingLen, swingLen)
float pivHi = ta.pivothigh(high, swingLen, swingLen)
var float legLo = na
var int   legLoBar = na
var float legHi = na
var int   legHiBar = na
if not na(pivLo)
    legLo := pivLo
    legLoBar := bar_index - swingLen
else if not na(legLo) and low < legLo
    legLo := low
    legLoBar := bar_index
if not na(pivHi)
    legHi := pivHi
    legHiBar := bar_index - swingLen
else if not na(legHi) and high > legHi
    legHi := high
    legHiBar := bar_index

// RSI divergence for TRADE 2 confirmation, from CONFIRMED price pivots only (known divPivLen bars after they formed).
// Bullish: price low lower/equal to the previous pivot low while RSI makes a higher low.
// Bearish: price high higher/equal to the previous pivot high while RSI makes a lower high.
float rsiV = ta.rsi(close, rsiLen)
float dPL = ta.pivotlow(low, divPivLen, divPivLen)
float dPH = ta.pivothigh(high, divPivLen, divPivLen)
var float lastPLp = na
var float lastPLr = na
var float lastPHp = na
var float lastPHr = na
var int   bullDivAt = na    // bar where the divergence was confirmed
var int   bullDivPiv = na   // bar of the pivot itself
var int   bearDivAt = na
var int   bearDivPiv = na
if not na(dPL)
    float rLo = rsiV[divPivLen]
    if not na(lastPLp) and not na(rLo) and not na(lastPLr) and dPL <= lastPLp and rLo > lastPLr
        bullDivAt := bar_index
        bullDivPiv := bar_index - divPivLen
    lastPLp := dPL
    lastPLr := rLo
if not na(dPH)
    float rHi = rsiV[divPivLen]
    if not na(lastPHp) and not na(rHi) and not na(lastPHr) and dPH >= lastPHp and rHi < lastPHr
        bearDivAt := bar_index
        bearDivPiv := bar_index - divPivLen
    lastPHp := dPH
    lastPHr := rHi

// ============================================================================
// VIRTUAL TRADE STATE (single source of truth for stats and drawings)
// v* = trade 1 (breakout), f* = trade 2 (golden zone)
// ============================================================================
var bool  vActive = false
var int   vDir = 0
var float vEntry = na
var float vSL = na
var float vTP = na
var float vSL0 = na       // stop and target as placed at entry, before any trade-2 management
var float vTP0 = na
var int   vEntryBar = na
var int   vEntryDay = na
var bool  vTaken = false
var bool  vPass = false
var bool  vReal = false   // trade 1 was actually sent to the Strategy Tester
var float vQty = na       // trade 1 units
var float vBudget = na    // risk budget (money) of this setup, na when risk sizing is off

var box   dTP = na
var box   dSL = na
var line  dLn = na

// trade-2 engine: fib 1 = where the breakout leg started, fib 0 = furthest point reached toward the TP
var bool  fOn = false        // trade 1 open and trade 2 still possible
var int   fDir = 0
var int   fStart = na        // breakout bar
var float fOrig = na         // fib 1 (swing high for sells / swing low for buys)
var int   fOrigBar = na
var float fExt = na          // fib 0 (swing low for sells / swing high for buys)
var int   fExtBar = na
var bool  fTakenDay = false
var bool  fPassDay = false
var bool  zArmed = false     // trade 2 limit order is live for the next bar
var float zLimit = na        // its entry price (golden zone)
var float zSL = na           // its stop
var float zTgt = na          // its target (na = trailing stop only)
var float zDeep = na         // deep edge of the golden zone (0.618): a confirmed entry must close above / below it
var float zQty = na          // units of trade 2
var float zRemain = na       // risk budget (money) left for trade 2

var bool  fActive = false
var float fEntry = na
var float fSL = na
var float fTP = na
var int   fEntryBar = na
var int   fEntryDay = na
var int   fEntryTime = na
var float fQty = na
var float fBest = na         // best price since the trade 2 entry (for the trailing stop)
var bool  fTrailOn = false   // the trailing stop has moved the trade 2 stop
var bool  fTaken = false
var bool  fPass = false

var box   fbTP = na
var box   fbSL = na
var line  fbLn = na

// fib drawing of the current swing
var box          fZone = na
var line         fLeg  = na
var array<line>  fDraw = array.new<line>()
var array<label> fTags = array.new<label>()

// stats: [0]=trades [1]=wins [2]=gross win pips [3]=gross loss pips [4]=equity [5]=peak [6]=max drawdown
//        [7]=current streak (+wins / -losses) [8]=longest winning streak [9]=longest losing streak
//        [10]=number of winning streaks [11]=number of losing streaks
var array<float> stAll  = array.new_float(12, 0.0)   // every trade (trade 1 + trade 2)
var array<float> stPass = array.new_float(12, 0.0)
var array<float> stFib  = array.new_float(12, 0.0)   // trade 2 only
var array<float> stFibP = array.new_float(12, 0.0)

f_rec(array<float> a, float net) =>
    array.set(a, 0, array.get(a, 0) + 1)
    if net > 0
        array.set(a, 1, array.get(a, 1) + 1)
        array.set(a, 2, array.get(a, 2) + net)
    else
        array.set(a, 3, array.get(a, 3) - net)
    float eq = array.get(a, 4) + net
    array.set(a, 4, eq)
    float pk = math.max(array.get(a, 5), eq)
    array.set(a, 5, pk)
    array.set(a, 6, math.max(array.get(a, 6), pk - eq))
    // streaks: a trade with net > 0 is a win, anything else is a loss (same rule as the win rate)
    float cur = array.get(a, 7)
    if net > 0
        if cur <= 0
            array.set(a, 10, array.get(a, 10) + 1)
            cur := 1
        else
            cur := cur + 1
        array.set(a, 8, math.max(array.get(a, 8), cur))
    else
        if cur >= 0
            array.set(a, 11, array.get(a, 11) + 1)
            cur := -1
        else
            cur := cur - 1
        array.set(a, 9, math.max(array.get(a, 9), -cur))
    array.set(a, 7, cur)

f_sg(float x, int dec) =>
    (x >= 0 ? "+" : "") + str.tostring(x, dec == 1 ? "#.#" : "#.##")

f_lvl(float r) =>
    fExt + r * (fOrig - fExt)

// where trade 1 closes once trade 2 is open
f_t1Tgt() =>
    t1Mode == "Own TP" ? vTP0 : t1Mode == "Trade 2 target" ? fExt + fDir * t2BufPips * pip :
         vEntry + fDir * basketPips * pip

// target of trade 2 for an entry at en (na = no fixed target, trailing stop only)
f_t2Tgt(float en, float t1Tgt) =>
    t2Mode == "Same exit as trade 1" ? t1Tgt : t2Mode == "Trailing stop" ? na :
         t2Mode == "Beyond fib 0" ? fExt + fDir * t2BufPips * pip : en + fDir * t2TpPips * pip

// exit check for an open trade. SL wins if SL and TP are both touched in the same bar (conservative).
// tp = na checks the stop only.
f_exit(int dir, float sl, float tp, int entryDay) =>
    bool hitSL = dir == 1 ? low <= sl : high >= sl
    bool hitTP = dir == 1 ? high >= tp : low <= tp
    bool timeDue = useTimeExit and (hour(time, tzS) >= closeHour or dayofmonth(time, tzS) != entryDay)
    float px = hitSL ? sl : hitTP ? tp : timeDue ? close : na
    string why = hitSL ? "SL" : hitTP ? "TP" : timeDue ? "TIME" : ""
    [px, why]

// stretch the boxes and entry line of a trade to the current bar
f_stretch(box b1, box b2, line ln) =>
    if not na(b1)
        box.set_right(b1, bar_index)
    if not na(b2)
        box.set_right(b2, bar_index)
    if not na(ln)
        line.set_x2(ln, bar_index)

// redraw the SL / TP boxes of a trade after its levels were moved
f_reshape(box bSL, box bTP, float en, float sl, float tp) =>
    if not na(bSL)
        box.set_top(bSL, math.max(en, sl))
        box.set_bottom(bSL, math.min(en, sl))
    if not na(bTP)
        box.set_top(bTP, math.max(en, tp))
        box.set_bottom(bTP, math.min(en, tp))

f_result(string pre, string why, float px, float gross, float net, string style, string extra) =>
    string tag = why == "TP" ? (net > 0 ? "WIN" : "TP") : why == "SL" ? "LOSS" : why == "TRAIL" ? "TRAIL" :
         gross >= 0 ? "TIME+" : "TIME-"
    color rc = net > 0 ? winColor : lossColor
    label.new(bar_index, px, pre + tag + " " + f_sg(gross, 1) + "p (net " + f_sg(net, 1) + ")" + extra,
         style=style, color=color.new(rc, 15), textcolor=color.white, size=size.tiny)

// one fib level: a line from fib 1 to the current bar, tagged on the left like the TradingView fib tool
f_fibLine(int x1, float y, string txt, color c, int w) =>
    array.push(fDraw, line.new(x1, y, bar_index, y, color=c, width=w))
    array.push(fTags, label.new(x1, y, txt + " (" + str.tostring(y, format.mintick) + ")",
         style=label.style_label_right, color=color.new(color.black, 100), textcolor=c, size=size.tiny))

f_fibStretch() =>
    if not na(fZone)
        box.set_right(fZone, bar_index)
    for l in fDraw
        line.set_x2(l, bar_index)

// a zone was replaced or is no longer live: its box stays on the chart, its fib lines are removed
f_fibClear() =>
    if not na(fLeg)
        line.delete(fLeg)
    for l in fDraw
        line.delete(l)
    for t in fTags
        label.delete(t)
    array.clear(fDraw)
    array.clear(fTags)

// ---- 0) trade 2 fill: the limit order placed at the previous close fills when price comes back into the zone ----
bool fillNow    = false
bool vMod       = false   // SL / TP of trade 1 changed on this bar
bool fibBuyBar  = false
bool fibSellBar = false
bool bullDivOk = not na(bullDivAt) and bar_index - bullDivAt <= divLook and bullDivPiv >= fStart
bool bearDivOk = not na(bearDivAt) and bar_index - bearDivAt <= divLook and bearDivPiv >= fStart
bool zTouch = zArmed and vActive and (fDir == 1 ? low <= zLimit : high >= zLimit)
bool confOk = false
float qFill = zQty
if confMode and zTouch
    float cRng  = high - low
    float cWick = fDir == 1 ? math.min(open, close) - low : high - math.max(open, close)
    bool rejOk  = not needRej or (cRng > 0 and cWick / cRng * 100 >= wickMin and (fDir == 1 ? close > open : close < open))
    // the candle must not touch the trade 2 stop and must close back above (buys) / below (sells) the 0.618
    bool holds  = fDir == 1 ? (close > zDeep and low > zSL) : (close < zDeep and high < zSL)
    bool divOk  = not needDiv or (fDir == 1 ? bullDivOk : bearDivOk)
    float tgtNow = f_t2Tgt(close, f_t1Tgt())
    bool tgtGood = na(tgtNow) or fDir * (tgtNow - close) > 0
    if useRiskSize
        qFill := math.min(zQty, math.floor(zRemain / math.abs(close - zSL)))
    confOk := rejOk and holds and divOk and tgtGood and qFill >= 1
if zArmed and vActive
    if (confMode ? confOk : zTouch)
        fillNow := true
        fActive := true
        fEntry := confMode ? close : (fDir == 1 ? math.min(zLimit, open) : math.max(zLimit, open))
        fQty := confMode ? qFill : zQty
        float t1Tgt = f_t1Tgt()
        fSL := zSL
        fTP := f_t2Tgt(fEntry, t1Tgt)
        fEntryBar := bar_index
        fEntryDay := dayofmonth(time, tzS)
        fEntryTime := time
        fBest := fEntry
        fTrailOn := false
        fTaken := fTakenDay
        fPass := fPassDay
        fibBuyBar := fTaken and fDir == 1
        fibSellBar := fTaken and fDir == -1
        fOn := false   // one trade 2 per breakout
        // trade 1 now aims for its exit setting: entry + N pips, or its own TP
        if vTP != t1Tgt
            vTP := t1Tgt
            vMod := true
        if fTaken
            if showTrades
                fbTP := na
                if not na(fTP)
                    fbTP := box.new(bar_index, math.max(fEntry, fTP), bar_index, math.min(fEntry, fTP),
                         border_color=color.new(winColor, 60), bgcolor=color.new(winColor, 85))
                fbSL := box.new(bar_index, math.max(fEntry, fSL), bar_index, math.min(fEntry, fSL),
                     border_color=color.new(lossColor, 60), bgcolor=color.new(lossColor, 85))
                fbLn := line.new(bar_index, fEntry, bar_index, fEntry, color=fibColor, style=line.style_dotted)
            if confMode
                strategy.entry(fDir == 1 ? "Zone Buy" : "Zone Sell", fDir == 1 ? strategy.long : strategy.short,
                     qty=fQty, comment="Golden zone confirmed")
            // the Strategy Tester order used the limit price; align its target with the actual fill
            strategy.exit(fDir == 1 ? "Zone Buy Exit" : "Zone Sell Exit", fDir == 1 ? "Zone Buy" : "Zone Sell",
                 stop=fSL, limit=fTP)
zArmed := false

// keep the drawings of open trades growing with the chart
if showTrades
    if vActive and vTaken
        f_stretch(dTP, dSL, dLn)
    if fActive and fTaken
        f_stretch(fbTP, fbSL, fbLn)
if showFib and fActive and fTaken
    f_fibStretch()

// ---- 1) resolve open trades. On the bar trade 2 fills, only stops are checked: whether price reached
//         the TP before or after the fill inside that bar is unknown, so no TP is counted there.
bool  timeExitNow = false
float vNetNow = na     // net pips of trade 1 if it closed on this bar (for the basket label)
if vActive and bar_index > vEntryBar
    [exitPx, why] = f_exit(vDir, vSL, fillNow ? na : vTP, vEntryDay)
    if not na(exitPx)
        float grossPips = vDir * (exitPx - vEntry) / pip
        float netPips = grossPips - costPips
        f_rec(stAll, netPips)
        dayNet := dayNet + netPips
        if vPass
            f_rec(stPass, netPips)
        if vTaken and showTrades
            f_stretch(dTP, dSL, dLn)
            f_result("", why, exitPx, grossPips, netPips, label.style_label_left, "")
        vNetNow := netPips
        timeExitNow := timeExitNow or why == "TIME"
        vActive := false
        fOn := false   // trade 2 only exists alongside an open trade 1

if fActive and bar_index >= fEntryBar
    [exitPx, why] = f_exit(fDir, fSL, fillNow ? na : fTP, fEntryDay)
    if not na(exitPx)
        string how = why == "SL" and fTrailOn ? "TRAIL" : why
        float grossPips = fDir * (exitPx - fEntry) / pip
        float netPips = grossPips - costPips
        f_rec(stAll, netPips)
        dayNet := dayNet + netPips
        f_rec(stFib, netPips)
        if fPass
            f_rec(stPass, netPips)
            f_rec(stFibP, netPips)
        if fTaken and showTrades
            f_stretch(fbTP, fbSL, fbLn)
            string basket = na(vNetNow) ? "" : " | both " + f_sg(vNetNow + netPips, 1) + "p net"
            string sty = fDir == 1 ? label.style_label_lower_left : label.style_label_upper_left
            f_result("2ND ", how, exitPx, grossPips, netPips, sty, basket)
        timeExitNow := timeExitNow or why == "TIME"
        fActive := false
        // trade 2 stopped out (not trailed out) while trade 1 is still open: trade 1 gets its own TP back
        if how == "SL" and vActive and vTP != vTP0
            vTP := vTP0
            vMod := true

// ---- 1b) trailing stop for trade 2: starts trailAfter minutes after it opened, then follows the best
//          price since its entry at trailPips. Moved on each close, never loosened, never past the close.
if useTrail and fActive and barstate.isconfirmed and bar_index > fEntryBar
    fBest := fDir == 1 ? math.max(fBest, high) : math.min(fBest, low)
    if time_close >= fEntryTime + trailAfter * 60000
        float trail = fBest - fDir * trailPips * pip
        trail := fDir == 1 ? math.min(trail, close) : math.max(trail, close)
        if fDir * (trail - fSL) > 0
            fSL := trail
            fTrailOn := true
            if fTaken
                if showTrades
                    f_reshape(fbSL, fbTP, fEntry, fSL, fTP)
                strategy.exit(fDir == 1 ? "Zone Buy Exit" : "Zone Sell Exit", fDir == 1 ? "Zone Buy" : "Zone Sell",
                     stop=fSL, limit=fTP)

if timeExitNow and strategy.position_size != 0
    strategy.close_all(comment="End of day")

// the trade-2 engine stops with the trading day
if fOn and (rangeNew or (useTimeExit and hour(time, tzS) >= closeHour))
    fOn := false

// ---- 2) trade 1: look for a new breakout on the candle that just closed ----
bool dayOk  = maxDayLoss <= 0 or dayNet > -maxDayLoss
bool canSig = barstate.isconfirmed and bkClose and rangeFresh and not inRange and inEntryWin and wkdayOk and
     tradesToday < maxTrades and not vActive and not fActive and dayOk and not (stopAfterWin and dayNet > 0)
bool longSig  = canSig and allowLong  and close > aHigh
bool shortSig = canSig and allowShort and close < aLow
bool anySig   = longSig or shortSig

bool tkPass = not na(tkRngPips) and tkRngPips < tokyoMax and tkRngPips >= tokyoMin and (not needTkDone or tkFinished)

// NEW: 200 EMA trend filter and RSI divergence filter for trade 1
bool emaOkL = not useEmaFilt or close > ema200
bool emaOkS = not useEmaFilt or close < ema200
bool divOkL = not useDivFilt or bullDivRecent
bool divOkS = not useDivFilt or bearDivRecent
bool dirOk  = longSig ? (emaOkL and divOkL) : (emaOkS and divOkS)

bool filtOk   = tkPass and dirOk                               // passes every filter (for the "Filtered" column)
bool takenBar = anySig and (not useTokyo or tkPass) and dirOk  // passes the ENABLED filters
bool skipBar  = anySig and not takenBar

if anySig
    int   d  = longSig ? 1 : -1
    float en = close
    // video: 13-pip range -> 7-pip stop (half, rounded up) -> 14-pip target (1:2)
    float rngPips = math.round((aHigh - aLow) / pip, 1)
    float slP = slMode == "Half range" ? math.max(1, math.ceil(rngPips / 2)) : slPips
    float tpP = slMode == "Half range" ? slP * rrTarget : tpPips
    float sl = en - d * slP * pip
    float tp = en + d * tpP * pip
    float q1 = qtyUnits
    float bud = na
    if useRiskSize
        bud := strategy.equity * riskPct / 100
        q1 := math.max(1, math.min(maxUnits, math.floor(bud * t1RiskShare / 100 / (slP * pip))))
    vActive := true
    vDir := d
    vEntry := en
    vSL := sl
    vTP := tp
    vSL0 := sl
    vTP0 := tp
    vQty := q1
    vBudget := bud
    vEntryBar := bar_index
    vEntryDay := dayofmonth(time, tzS)
    vTaken := takenBar
    vPass := filtOk
    vReal := false
    tradesToday := tradesToday + 1

    // start the trade-2 engine on this breakout leg
    fOn := useFib
    fDir := d
    fStart := bar_index
    fOrig := d == 1 ? legLo : legHi
    fOrigBar := d == 1 ? legLoBar : legHiBar
    fExt := d == 1 ? bkHi : bkLo
    fExtBar := bar_index + (d == 1 ? bkHiOff : bkLoOff)
    fTakenDay := takenBar
    fPassDay := filtOk
    fZone := na
    fLeg := na
    array.clear(fDraw)
    array.clear(fTags)

    if takenBar
        if showTrades
            dTP := box.new(bar_index, math.max(en, tp), bar_index, math.min(en, tp),
                 border_color=color.new(winColor, 60), bgcolor=color.new(winColor, 85))
            dSL := box.new(bar_index, math.max(en, sl), bar_index, math.min(en, sl),
                 border_color=color.new(lossColor, 60), bgcolor=color.new(lossColor, 85))
            dLn := line.new(bar_index, en, bar_index, en, color=color.new(color.gray, 0), style=line.style_dotted)
        if strategy.position_size == 0
            vReal := true
            if longSig
                strategy.entry("Buy", strategy.long, qty=q1, comment="Tokyo BO Buy")
                strategy.exit("Buy Exit", "Buy", stop=sl, limit=tp)
            else
                strategy.entry("Sell", strategy.short, qty=q1, comment="Tokyo BO Sell")
                strategy.exit("Sell Exit", "Sell", stop=sl, limit=tp)
    else if showSkips
        string skipTxt = (useTokyo and not tkPass) ? "skip: Tokyo " + (na(tkRngPips) ? "n/a" : str.tostring(tkRngPips, "#.#") + "p") :
             longSig ? (not emaOkL ? "skip: below EMA" : "skip: no bull div") :
             (not emaOkS ? "skip: above EMA" : "skip: no bear div")
        label.new(bar_index, d == 1 ? high : low, skipTxt,
             style=d == 1 ? label.style_label_down : label.style_label_up,
             color=color.new(color.gray, 40), textcolor=color.white, size=size.tiny)

// ---- 3) trade 2: after every close, recalculate the fib and keep a limit order in its golden zone ----
// The zone must be on the losing side of trade 1, so trade 2 can only fill after price reverses against
// trade 1 and comes back into the zone. Moving toward the TP never fills it.
if fOn and barstate.isconfirmed and bar_index >= fStart
    bool newExt = fDir == 1 ? high > fExt : low < fExt
    if newExt
        fExt := fDir == 1 ? high : low
        fExtBar := bar_index
    float zLo    = f_lvl(fibZoneLo)
    float zHi    = f_lvl(fibZoneHi)
    float zEntry = f_lvl(fibEntryLvl) + fDir * fibEntryTol * pip
    float stopPx = f_lvl(fibStopLvl) - fDir * fibStopBuf * pip
    float tgt    = f_t2Tgt(zEntry, f_t1Tgt())
    bool  broken = fDir == 1 ? low <= stopPx : high >= stopPx
    // the trade 2 target, if any, has to be on its profit side
    bool  tgtOk  = na(tgt) or fDir * (tgt - zEntry) > 0
    // NEW: optional 200 EMA filter for trade 2 (buys only above the EMA, sells only below)
    bool  emaOkT2 = not useEmaT2 or (fDir == 1 ? close > ema200 : close < ema200)
    if broken
        fOn := false   // price already went through the trade 2 stop level: no trade 2 today
    else if inEntryWin and fDir * (zEntry - vEntry) < 0 and tgtOk and emaOkT2
        float risk = math.abs(zEntry - stopPx)
        if fibMinRR <= 0 or na(tgt) or math.abs(tgt - zEntry) >= fibMinRR * risk
            // keep the trade 1 stop beyond the trade 2 stop so trade 1 is still open when price reaches the zone
            float wantSL = fibMoveSL ? (fDir == 1 ? math.min(vSL0, stopPx) : math.max(vSL0, stopPx)) : vSL
            // combined risk: trade 1 at its (widened) stop + trade 2 at its stop must fit the setup budget
            float qT2 = qtyUnits
            float remain = na
            if useRiskSize
                remain := vBudget - vQty * math.abs(vEntry - wantSL)
                qT2 := math.min(maxUnits, math.floor(remain / math.abs(zEntry - stopPx)))
            if fDir * (wantSL - zEntry) < 0 and qT2 >= 1 and dayOk
                if wantSL != vSL
                    vSL := wantSL
                    vMod := true
                zArmed := true
                zLimit := zEntry
                zSL := stopPx
                zTgt := tgt
                zDeep := zHi
                zQty := qT2
                zRemain := remain
    // fib drawing: each zone is drawn from the candle it was calculated on, so the chart shows which
    // zone was live at any moment. A replaced zone keeps its box; its fib lines are removed.
    if showFib and fTakenDay
        if not na(fZone) and (newExt or not zArmed)
            f_fibClear()
            fZone := na
            fLeg := na
        if zArmed
            if na(fZone)
                fZone := box.new(bar_index, math.max(zLo, zHi), bar_index, math.min(zLo, zHi),
                     border_color=color.new(fibColor, 100), bgcolor=color.new(fibColor, 80))
                fLeg := line.new(fOrigBar, fOrig, fExtBar, fExt,
                     color=color.new(legColor, 30), style=line.style_dashed)
                f_fibLine(bar_index, fOrig, "1", legColor, 1)
                f_fibLine(bar_index, zHi, str.tostring(fibZoneHi), fibColor, 1)
                f_fibLine(bar_index, zLo, str.tostring(fibZoneLo), fibColor, 1)
                f_fibLine(bar_index, fExt, "0", legColor, 1)
                f_fibLine(bar_index, stopPx, "SL " + str.tostring(fibStopLvl), stopColor, 2)
            else
                f_fibStretch()

// Strategy Tester: the trade 2 limit order is re-placed at every close while armed, cancelled otherwise
if zArmed and fTakenDay and not confMode
    if fDir == 1
        strategy.entry("Zone Buy", strategy.long, qty=zQty, limit=zLimit, comment="Golden zone Buy")
        strategy.exit("Zone Buy Exit", "Zone Buy", stop=zSL, limit=zTgt)
    else
        strategy.entry("Zone Sell", strategy.short, qty=zQty, limit=zLimit, comment="Golden zone Sell")
        strategy.exit("Zone Sell Exit", "Zone Sell", stop=zSL, limit=zTgt)
else
    strategy.cancel("Zone Buy")
    strategy.cancel("Zone Sell")

// push any stop / target change on trade 1 to the chart and the Strategy Tester
if vMod and vTaken
    if showTrades
        f_reshape(dSL, dTP, vEntry, vSL, vTP)
    if vReal and strategy.position_size != 0
        strategy.exit(vDir == 1 ? "Buy Exit" : "Sell Exit", vDir == 1 ? "Buy" : "Sell", stop=vSL, limit=vTP)

// ============================================================================
// CHART OUTPUT
// ============================================================================
bool showLvls = showRange and rangeFresh and not inRange
plot(showLvls ? aHigh : na, "Range High", color=hiColor, linewidth=2, style=plot.style_linebr)
plot(showLvls ? aLow  : na, "Range Low",  color=loColor, linewidth=2, style=plot.style_linebr)
bgcolor(showShade and inRange ? color.new(color.blue, 92) : na, title="Range session")
plotshape(longSig and takenBar,  "Trade 1 buy",  shape.triangleup,   location.belowbar,
     color=winColor,  size=size.small, text="BUY")
plotshape(shortSig and takenBar, "Trade 1 sell", shape.triangledown, location.abovebar,
     color=lossColor, size=size.small, text="SELL")
plotshape(fibBuyBar,  "Trade 2 buy",  shape.triangleup,   location.belowbar, color=fibColor, size=size.small, text="2ND")
plotshape(fibSellBar, "Trade 2 sell", shape.triangledown, location.abovebar, color=fibColor, size=size.small, text="2ND")

// ============================================================================
// COMPARISON TABLE: every breakout vs only trades that pass the filters (Tokyo + EMA + divergence)
// ============================================================================
f_pos(p) =>
    p == "Top Right" ? position.top_right : p == "Top Left" ? position.top_left :
         p == "Bottom Right" ? position.bottom_right : position.bottom_left

var table tb = table.new(f_pos(tablePos), 3, 15, bgcolor=color.new(color.black, 15),
     border_width=1, border_color=color.new(color.gray, 50))

f_cell(int col, int row, string txt, color tc) =>
    table.cell(tb, col, row, txt, text_color=tc, text_size=size.small)

f_stats(array<float> a) =>
    float n  = array.get(a, 0)
    float w  = array.get(a, 1)
    float gp = array.get(a, 2)
    float gl = array.get(a, 3)
    float eq = array.get(a, 4)
    float dd = array.get(a, 6)
    string wr = n > 0 ? str.tostring(w / n * 100, "#.#") + "%" : "-"
    string pf = gl > 0 ? str.tostring(gp / gl, "#.##") : (gp > 0 ? "inf" : "-")
    string av = n > 0 ? f_sg(eq / n, 2) : "-"
    [str.tostring(n, "#"), wr, f_sg(eq, 1), pf, str.tostring(dd, "#.#"), av]

// winning / losing streaks: longest and average length (in trades)
f_streaks(array<float> a) =>
    float n  = array.get(a, 0)
    float w  = array.get(a, 1)
    float ws = array.get(a, 10)
    float ls = array.get(a, 11)
    string mw = str.tostring(array.get(a, 8), "#")
    string ml = str.tostring(array.get(a, 9), "#")
    string aw = ws > 0 ? str.tostring(w / ws, "#.#") : "-"
    string al = ls > 0 ? str.tostring((n - w) / ls, "#.#") : "-"
    [mw == "" ? "0" : mw, ml == "" ? "0" : ml, aw, al]

// trades (win rate) net pips, in one cell
f_brief(array<float> a, bool enabled) =>
    [n, wr, net, pf, dd, av] = f_stats(a)
    enabled ? n + " (" + wr + ") " + net + "p" : "off"

if showTable and barstate.islast
    [nA, wrA, netA, pfA, ddA, avA] = f_stats(stAll)
    [nP, wrP, netP, pfP, ddP, avP] = f_stats(stPass)
    f_cell(0, 0, rangeSrc == "Tokyo session" ? "Tokyo Breakout" : "Asian Breakout", color.yellow)
    f_cell(1, 0, "All breakouts", color.yellow)
    f_cell(2, 0, "Filtered", color.yellow)
    f_cell(0, 1, "Trades (trade 1 + trade 2)", color.white)
    f_cell(1, 1, nA, color.white)
    f_cell(2, 1, nP, color.white)
    f_cell(0, 2, "Win rate", color.white)
    f_cell(1, 2, wrA, color.white)
    f_cell(2, 2, wrP, color.white)
    f_cell(0, 3, "Net pips (after costs)", color.white)
    f_cell(1, 3, netA, array.get(stAll, 4) >= 0 ? color.lime : color.red)
    f_cell(2, 3, netP, array.get(stPass, 4) >= 0 ? color.lime : color.red)
    f_cell(0, 4, "Profit factor", color.white)
    f_cell(1, 4, pfA, color.white)
    f_cell(2, 4, pfP, color.white)
    f_cell(0, 5, "Max drawdown (pips)", color.white)
    f_cell(1, 5, ddA, color.white)
    f_cell(2, 5, ddP, color.white)
    f_cell(0, 6, "Avg net / trade (pips)", color.white)
    f_cell(1, 6, avA, color.white)
    f_cell(2, 6, avP, color.white)
    f_cell(0, 7, "Skipped by filters", color.white)
    f_cell(1, 7, "-", color.gray)
    f_cell(2, 7, str.tostring(array.get(stAll, 0) - array.get(stPass, 0), "#"), color.white)
    f_cell(0, 8, "Trade 2 (win) net", color.white)
    f_cell(1, 8, f_brief(stFib, useFib), useFib ? color.white : color.gray)
    f_cell(2, 8, f_brief(stFibP, useFib), useFib ? color.white : color.gray)
    [mwA, mlA, awA, alA] = f_streaks(stAll)
    [mwP, mlP, awP, alP] = f_streaks(stPass)
    f_cell(0, 9, "Longest winning streak", color.white)
    f_cell(1, 9, mwA + " trades", color.lime)
    f_cell(2, 9, mwP + " trades", color.lime)
    f_cell(0, 10, "Longest losing streak", color.white)
    f_cell(1, 10, mlA + " trades", color.red)
    f_cell(2, 10, mlP + " trades", color.red)
    f_cell(0, 11, "Avg winning streak", color.white)
    f_cell(1, 11, awA, color.white)
    f_cell(2, 11, awP, color.white)
    f_cell(0, 12, "Avg losing streak", color.white)
    f_cell(1, 12, alA, color.white)
    f_cell(2, 12, alP, color.white)
    f_cell(0, 13, "Active filters:", color.gray)
    f_cell(1, 13, (useTokyo ? "Tokyo<" + str.tostring(tokyoMax, "#") + " " : "") + (useEmaFilt ? "EMA " : "") + (useDivFilt ? "Div " : "") + (useEmaT2 ? "EMA-T2" : ""), color.gray)
    f_cell(2, 13, "cost " + str.tostring(costPips, "#.#") + "p/trade", color.gray)
    f_cell(0, 14, "EMA / RSI div (now)", color.gray)
    f_cell(1, 14, na(ema200) ? "-" : (close > ema200 ? "above EMA" : "below EMA"), color.gray)
    f_cell(2, 14, bullDivRecent ? "bull div" : bearDivRecent ? "bear div" : "no div", color.gray)
```

## 4. Dashboard — added requirement (Phase 8 scope; documented here for completeness)

Build a responsive web dashboard (React + TypeScript frontend, Python
FastAPI backend, WebSocket/SSE realtime updates, SQLite→PostgreSQL
persistence) as an operational interface to the Python supervisor and
database — never an independent trading engine, never sending broker
orders directly. Pages: Overview, Challenge Progress, Live Trading, Trade
History, Performance Analytics, Risk Monitor, Strategy Configuration,
Engine Comparison, System Health, Logs and Audit Trail. Every metric must
be broker-reconciled and timestamped; floating P&L is always shown
separate from realized P&L; historical/demo/live results are never
combined without an explicit label; no dashboard control may bypass the
backend risk engine or cause direct execution; the kill switch stops new
entries but not existing-position management, unless a separately
confirmed emergency-liquidation action is used. Full page-by-page detail,
API endpoints, and acceptance criteria are preserved in this project's
conversation history and will be elaborated into its own design document
at the start of Phase 8.

## Appendix B — Source and artifact notes

- The challenge spreadsheet screenshots were transcribed into this
  document; the original spreadsheet file itself was not uploaded.
- The initial performance screenshot values are transcribed, not
  independently verified from a broker or Strategy Tester export.
- This Markdown file is a project/conversation record and a design scope
  document. It is not a claim that the automation has been implemented,
  backtested, validated, or approved for live trading.
