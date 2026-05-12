# Backlog and scope lock

## Active scope for v0.2.0a3

Allowed now:

- beginner-friendly single-agent API (`World2D.from_ascii()`, `WhiteBoxAgent.from_world()`, `run_trial()`);
- manual `ActionRegistry` usage;
- custom action handlers via `Protocol`;
- type-safe `ActionResult` helper constructors;
- ledger-safe custom ATP effects through `EnergyEffect`;
- custom `World2D` metadata cells and `WorldObject` metadata;
- plugin discovery through Python entry points;
- object-returning `Simulation.run()` for controlled multi-agent research experiments;
- deterministic manual, profiled, lineage-seeded, grid, Poisson-like, and `latin_hypercube_lite` initialization.

## Completed in the v0.2.0 alpha line

- Profiled initialization and deterministic factory helpers.
- Library-first `Simulation.run()` returning `SimulationResult`.
- Entry-point plugin discovery with group `codontrace.actions`.
- `ActionResult.executed()`, `ActionResult.blocked()`, and `ActionResult.failed()` helper constructors.
- Runtime `ActionResult.status` validation.
- `WhiteBoxAgent.from_world()` and `WhiteBoxAgent.run_trial()` for the DX-10 beginner path.

## Deferred to v0.2.0b1 or later

- optional Gymnasium adapter;
- optional OTel-like export schema;
- behavior segment utilities;
- richer experiment artifact helpers owned by user applications, not core automatic file writers.

## Deferred to v0.3+

- population evolution;
- selection;
- birth/death lifecycle;
- multi-agent state complexity beyond the current experimental `Simulation.run()` path;
- D0 novelty baseline;
- discovery protocol implementation;
- ADF or dynamic vocabulary growth;
- DecisionGraph / CausalGraph.

## Forbidden in core without explicit future scope approval

- GUI/dashboard;
- cloud API;
- LLM integration;
- OpenTelemetry SDK dependency in core;
- Gymnasium dependency in core;
- pluggy dependency;
- automatic report, notebook, PDF, HTML, CSV, or hidden output directory generation.

## Never claim without evidence

- AGI;
- consciousness;
- LLM replacement;
- biological life simulation;
- production-grade autonomous intelligence;
- robotics production control;
- open-ended discovery;
- human-level or unsupported human-compatible behavior;
- large-scale performance without benchmark scripts and reproducible evidence.
