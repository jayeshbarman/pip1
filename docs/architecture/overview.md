# Architecture Overview

Source: Phase 1 design doc §2.3 ("Architecture") and §2.7 ("Execution
authority and EA responsibilities") —
[`docs/superpowers/specs/2026-12-16-pip1-phase1-design.md`](../superpowers/specs/2026-12-16-pip1-phase1-design.md).

## The 8 components

1. **TradingView Pine Script** — reference strategy and chart/backtest
   implementation. The frozen source of behavioral truth; never executes
   broker orders.
2. **PineTS (TypeScript runtime)** — an independently maintained and
   tested Pine-compatible implementation, built and verified against
   TradingView's behavior. Never executes broker orders.
3. **Native MQL5 strategy engine** — independently reproduces the
   strategy's calculations and signals inside the MT5 ecosystem. Never
   executes broker orders by itself; its signals, once validated, may
   drive the MQL5 Expert Advisor.
4. **MQL5 Expert Advisor (EA)** — the sole broker-order execution
   authority. See "Execution authority" below.
5. **Python FastAPI supervisor** — validates signals, manages the 30-level
   challenge, coordinates risk, supervises the EA, and reconciles broker
   state against the database.
6. **SQLite database** — persistent state, events, trades, levels,
   commands, and audit history (schema portable to PostgreSQL).
7. **React + TypeScript dashboard** — challenge progress, positions,
   performance, risk, and system health, backed by reconciled data only.
8. **Python event-driven backtesting engine** — historical simulation and
   statistical analysis, with realistic costs and no lookahead.

## Data / command flow

```
TradingView Pine  ----\
PineTS engine     -----> (shadow / comparison mode only; no orders)
Native MQL5 engine ---/
        |
        | validated signal (only ONE engine is the active signal
        | provider for execution at a time)
        v
Python FastAPI supervisor
  - signal normalizer -> challenge manager -> risk calculator
  - recovery coordinator -> execution gateway
        |
        | authorized command (idempotency key, command id)
        v
MQL5 Expert Advisor
  - validates symbol/account/permissions/spread/volume/stops/margin
  - executes orders, reports fills, manages both legs + basket exits
        |
        v
      Broker (MT5)
        |
        | reconciled balance/equity/positions/orders/deals
        v
Python supervisor  --------------------------------------> SQLite DB
                                                                 |
                                                                 v
                                                      React dashboard (read-only)
```

## Execution authority

- The **MQL5 EA is the only component permitted to send broker orders**.
  TradingView, PineTS, and the native MQL5 strategy engine never execute
  orders directly — they produce signals or run in shadow/comparison mode.
- Only **one strategy signal provider** may be the active execution source
  for an account at a time; every other engine stays in shadow mode for
  parity comparison.
- Commands carry a **command id and an idempotency key** so a lost response
  can never cause a duplicate order; "accepted" and "broker-confirmed
  filled" are distinct, explicitly tracked states.
- **Hedging vs. netting:** independently managing Trade 1 and Trade 2 as
  separate open positions requires a hedging account. The EA must detect a
  netting account and reject unsupported independent-leg execution rather
  than silently collapsing the two legs — this account-mode question is
  still open (see `docs/pine-audit/unresolved-rules.md`).
