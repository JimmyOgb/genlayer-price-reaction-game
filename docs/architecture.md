# Architecture — Price Reaction Game

## Overview

`PriceReactionGame` is a GenLayer Intelligent Contract that runs a round-based
prediction game. Each round binds a real-world asset price to a window of
natural-language player submissions, then uses an LLM to judge those
submissions against the actual price outcome and market context.

The contract has no constructor arguments and stores everything in a flat,
GenVM-compatible state shape.

---

## State

| Field | Type | Purpose |
|---|---|---|
| `current_round_id` | `u32` | Monotonically increasing round counter. |
| `rounds` | `TreeMap[str, str]` | Completed round results, keyed by `str(round_id)`, value is a JSON string. |
| `round_active` | `bool` | Whether a round is currently open for submissions. |
| `round_asset` | `str` | Asset symbol/name for the active round. |
| `round_start_price` | `float` | Captured price at round start. |
| `round_submissions` | `TreeMap[str, str]` | Active round's submissions, keyed by sender address. |

GenVM constraints respected here:
- Sized integers (`u32`) instead of plain `int` for state.
- `TreeMap` keys are always `str` — round IDs are stored as `str(round_id)`.
- No `Optional[dict]` state — "no active round" is represented with flat
  primitives (`round_active = False`, empty string/float defaults) rather than
  `None`.
- Single-level `TreeMap[str, str]` storage only — no nested structures, no
  `VecDB`.

---

## Non-Determinism & Consensus Strategy

GenLayer validators each independently execute non-deterministic (`nondet`)
blocks — web requests, LLM calls — and then must reach consensus on the
result via an equivalence principle. This contract uses two different
principles depending on how "comparable" the underlying data is expected to
be across validators:

### 1. `gl.eq_principle.strict_eq` — exact equivalence

Used for:
- Crypto price fetches (`BTC`, `ETH`, `SOL`) via the Coinbase spot price API.
- News/context fetch for the resolution prompt.

These calls hit a structured API or return raw page content — the value
returned should be effectively identical across validators, so strict
equality is appropriate and cheap to verify.

### 2. `gl.eq_principle.prompt_non_comparative` — tolerant equivalence

Used for:
- Local/regional asset price extraction (LLM parses a price out of search
  result HTML — wording and exact byte content can vary between validator
  fetches, so a numeric tolerance band ("within 10%") is used instead of
  exact match).
- Round resolution / LLM judging (`run_eval`) — the LLM's natural-language
  output will never be byte-identical across validators. Instead, the
  equivalence prompt validates *structure and constraints*: valid JSON,
  required top-level keys present, every score in `[0, 100]`, and every
  submitted address represented in the evaluation list.

This split keeps gas/verification cheap where data is deterministic, and
correctly tolerant where it isn't — without ever trusting a single
validator's raw LLM output unchecked.

---

## Round Lifecycle

```
 ┌─────────────────┐
 │ start_new_round  │  fetch start price (strict_eq or non_comparative
 │                  │  depending on asset type) → round_active = True
 └────────┬─────────┘
          │
          ▼
 ┌─────────────────┐
 │ submit_reaction  │  ×N players, while round_active
 │   (repeatable)   │
 └────────┬─────────┘
          │
          ▼
 ┌─────────────────┐
 │  resolve_round   │  fetch end price → fetch news context →
 │                  │  build judging prompt → run_eval (LLM, validated) →
 │                  │  persist to `rounds[round_id]` → round_active = False
 └──────────────────┘
```

A new round cannot be started while one is already active — `start_new_round`
raises if `round_active` is `True`. This keeps the active-round state simple
(single asset, single price, single submission pool) rather than needing to
track multiple concurrent rounds in state.

---

## Judging Prompt Design

The resolution prompt feeds the LLM:
- Asset, start price, end price, computed `price_change_pct`
- Up to 800 characters of fresh news/market context
- The full JSON map of player submissions

It requires a strict JSON response shape (`round_summary`, `asset`,
`previous_price`, `current_price`, `price_change_pct`, `evaluations[]`,
`winner`, `top_insight`), with each evaluation carrying a `score`,
`breakdown`, `feedback`, and `rank`. The `run_eval` helper performs structural
validation (JSON object, `evaluations` is a list, every score numeric and in
range) *before* the result is handed to the equivalence principle — so
malformed LLM output fails fast and triggers a retry/re-evaluation by
validators rather than silently corrupting on-chain state.

---

## Design Notes & Trade-offs

- **Single active round at a time** keeps state simple and avoids the need
  for per-round submission pools in long-term storage — only resolved rounds
  are persisted (in `rounds`), and the active round's submissions are
  discarded from working state once resolved (the judged result, including
  each submission's text, is preserved inside the persisted JSON instead).
- **10% tolerance band** for non-crypto price extraction balances the
  reality of LLM-parsed web content against the need for validator
  consensus — too strict and rounds would frequently fail to resolve due to
  validators fetching slightly different page snapshots.
- **No `VecDB`, no constructor args** — consistent with the project's broader
  GenLayer contract conventions for simplicity and predictable gas behavior.
