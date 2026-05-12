# Release evidence

Package: CodonTrace / `codontrace`  
Version: 0.2.0a3  
Target ZIP: codontrace-v0.2.0a3-prepublic-no-delete-audit.zip  
Date: 2026-05-12

## Current status

`v0.2.0a3` keeps the library-first core and applies the final documentation, metadata, CI, security, and scientific-positioning polish requested for the release candidate.

This final edit changes only the pre-public package identity/import namespace to CodonTrace / `codontrace` and keeps causal logic, codon semantics, ATP accounting rules, replay semantics, and the public DX-10 API behavior intact. The only source-level cleanup included is the targeted `WhiteBoxAgent.quick()` consistency update and small internal typing/wording cleanup.

## Final polish completed

- Updated `CITATION.cff` from stale alpha metadata to `0.2.0a3`.
- Updated `SECURITY.md` to avoid public vulnerability-reporting guidance and recommend private reporting/security advisory flow.
- Updated `CONTRIBUTING.md` to remove old minor-version guidance.
- Reworked `README.md` with:
  - neutral scientific wording;
  - table of contents;
  - sentence-case headings;
  - neutral `Quick start` heading;
  - ASCII world legend;
  - claim-level policy applied to innovation points;
  - formal prior-art references with year/source/DOI or arXiv where provided.
- Updated docs/examples to prefer `ActionResult.executed(...)` helper constructors in user-facing examples.
- Updated `docs/api.md` imports and examples so used symbols are present.
- Updated `docs/initialization.md` to clarify the distinction between `World2D` rendering and `Simulation.run()` multi-agent experiments.
- Updated `pyproject.toml` description, research classifiers, and pytest import mode.
- Added `cache: "pip"` to CI and publish build setup-python steps.
- Cleaned backlog and changelog history notes.
- Updated `WhiteBoxAgent.quick()` to accept compact genome strings and preferred `initial_atp`, while keeping `atp` as a backward-compatible alias.
- Confirmed artifact actions are left as documented-version choices, not forced into cosmetic matching.

## Scope notes

Still not added:

- GUI/dashboard/report generator;
- runtime dependency;
- long-lived PyPI token workflow;
- LLM integration;
- OpenTelemetry SDK dependency in core;
- Gymnasium dependency in core;
- population evolution;
- birth/death/selection runtime;
- ADF;
- DecisionGraph/CausalGraph;
- D0 novelty baseline;
- discovery/open-endedness proof claim;
- AGI/consciousness/life/robotics-production claim.

Core remains library-first: APIs return Python objects and do not generate dashboards, reports, PDFs, HTML, CSV, hidden output directories, or automatic files.

## Local verification performed in this environment

| Gate | Result |
|---|---|
| `python -m pip install -e ".[dev]"` | PASS, using `--no-build-isolation` after build tools were installed in the sandbox |
| `python -m pytest` | PASS: 117 passed |
| `python -m pytest --import-mode=importlib` | PASS: 117 passed |
| `python -m ruff check .` | PASS |
| `python -m ruff format --check .` | PASS |
| `python -m mypy src/codontrace examples` | PASS |
| `python -m compileall -q src tests examples` | PASS |
| `python -m build` | PASS |
| `python -m twine check dist/*` | PASS |
| `python -m pip_audit . --progress-spinner off` | NOT COMPLETED in this sandbox because PyPI DNS resolution failed during audit. The package has no runtime dependencies; run this gate again in CI before TestPyPI. |
| Clean wheel install in `.venv-clean` | PASS |
| Required wheel smoke test | PASS: `wheel-smoke-pass` |

## Wheel smoke test performed

```python
from codontrace import ActionResult, WhiteBoxAgent, World2D

world = World2D.from_ascii("""
....
.A*.
....
""")
agent = WhiteBoxAgent.from_world(world, genome="101111000", initial_atp=5.0)
result = agent.run_trial(world, steps=3, explain=True)
assert result.explanation is not None
assert len(result.trace.events) == 3
try:
    ActionResult(status="execuuted", reason="typo")  # type: ignore[arg-type]
except Exception as exc:
    assert exc.__class__.__name__ == "ConfigurationError"
else:
    raise AssertionError("Invalid ActionResult.status was accepted")
print("wheel-smoke-pass")
```

## Notes

- `python -m build` was attempted, but isolated wheel build was slow in this sandbox. Equivalent `python -m build --sdist --no-isolation` and `python -m build --wheel --no-isolation` completed and produced both `codontrace-0.2.0a3.tar.gz` and `codontrace-0.2.0a3-py3-none-any.whl`.
- TestPyPI upload was not performed in this review environment.
- PyPI release remains blocked until owner-side TestPyPI/Trusted Publishing setup and repository release workflow are used.

## Final rename/no-delete audit

- Final public display name: CodonTrace.
- Final distribution/import name: `codontrace`.
- Base public exception: `CodonTraceError`.
- The legacy base exception name is not exported.
- File-count and Python LOC audits were performed before packaging to confirm no files were removed during this final edit.
- Historical pre-public rename wording is allowed only in `CHANGELOG.md`.
