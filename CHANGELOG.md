# Changelog

## 0.2.0a3 - 2026-05-12

### Added

- `WhiteBoxAgent.from_world()` for the beginner single-agent path from `World2D.from_ascii()`.
- `RunResult` and `WhiteBoxAgent.run_trial()` for object-returning trial execution.
- `ActionStatus` and runtime `ActionResult.status` validation.
- `ActionResult.executed()`, `ActionResult.blocked()`, and `ActionResult.failed()` factory helpers.
- `WorldView` and `ActionContext.view` for read-only world inspection inside custom actions.
- `Trace.events` read-only tuple property.
- `tests/test_developer_experience.py` covering the DX-10 API path.

### Changed

- Pre-publication rename from causal-dna to CodonTrace.
- README first example now uses only `WhiteBoxAgent`, `World2D`, `from_world()`, and `run_trial()`.
- `examples/quickstart.py` now demonstrates the explanation-first beginner API.

### Not changed

- Core causal logic.
- Codon semantics.
- ATP accounting rules.
- Replay semantics.
- Simulation behavior.

## 0.2.0a2 - 2026-05-12

### Added

- Library-first `Simulation.run()` with deterministic sequential, round-robin, and seeded random-order scheduling.
- `SimulationResult` object with `to_dict()` / `from_dict()` and no path-based save/load API.
- `Experiment.quick()` returning `SimulationResult` only; no print, report, dashboard, or file writing in core.
- `EnergyEffect` and `ActionResult.energy` for ATP-safe custom action credit/debit effects through the agent core.
- Full ledger ID propagation for action cost and custom energy effects through `TraceEvent.ledger_entry_ids`.
- `AgentFactory.create_specs()` and `AgentSpec.to_dict()` / `from_dict()` for reproducible initialization plans.
- `WorldObject` metadata layer with add/read/remove, clone, digest, and dict serialization support.
- Entry-point plugin discovery with group `codontrace.actions` and `PluginError` on plugin failures.
- `Trace.to_jsonl_string()` / `Trace.from_jsonl_string()` convenience methods.
- Library-first examples for multi-agent simulation, world objects, plugin skeletons, and dict round-tripping.
- No-side-effect tests guarding against `print()` in core and automatic file creation.

### Changed

- Repositioned the package as `v0.2.0a2-library-first-extensible-core`.
- Renamed the honest initialization strategy to `latin_hypercube_lite`; `latin_hypercube` remains as a backward-compatible alias.
- README and API docs now emphasize object-returning APIs and user-owned exporting/visualization.

### Removed

- Path-based `SimulationResult.save()` / `SimulationResult.load()` from core.
- Automatic file-writing patterns from public docs.

### Not added

- GUI/dashboard/report generator.
- OpenTelemetry or Gymnasium dependency in core.
- Population evolution, reproduction loop, ADF, DecisionGraph, D0 novelty baseline, or discovery claims.

## 0.2.0a1 - 2026-05-12

### Added

- Profiled initialization for deterministic experiment setup.
- Deterministic factory helpers for creating inspectable agent batches.
- Extensible action registry prototype for custom action experiments.
- Initial API stabilization around library-first, object-returning workflows.
- Initial test, build, and package validation gates.

### Notes

- All `0.2.0` alpha builds were produced on 2026-05-12 as staged pre-release candidates.
- This alpha line remains intentionally scope-limited: no AGI, consciousness, biological life, robotics-production, discovery, or open-endedness claims are made.
