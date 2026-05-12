# Concepts

## Core Kernel

`codontrace` uses executable semantic genomes, ATP-constrained white-box agents, audit-ready trace events, and deterministic replay.

## Extensible actions

In `v0.2.0a3`, actions are resolved by string action name. The default `Action` enum remains for backward compatibility, but custom codons may use strings such as `"REST"`.

`ActionRegistry` maps action names to handlers. Handlers accept `ActionContext` and return `ActionResult`.

Handlers must not bypass:

- `ATPAccount`
- `ATPLedgerEntry`
- `TraceEvent`
- deterministic replay

## ATP policy

`codontrace` uses Policy A: every attempted action consumes ATP if enough ATP is available, even if the world blocks the effect later. If ATP is insufficient, the action is blocked and no ATP ledger entry is created.

## Trace

`Trace` is an append-only sequence of `TraceEvent` objects. In `v0.2.0a3`, Trace remains an in-memory object list with optional JSONL string conversion, not a streaming event bus or file writer. A `subscribe()`/`TraceStream` pattern is deferred.

## World2D custom cells

Custom cell markers are metadata only. They are not walls, resources, or ATP. Custom action handlers may read them with `get_custom_cell()`.

## Non-claims

This project does not claim AGI, biological simulation, discovery, population evolution, or production autonomous intelligence.
