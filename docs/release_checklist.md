# Release Checklist

Before any TestPyPI attempt, run on GitHub.com hosted runners:

```bash
python -m pip install -e ".[dev]"
python -m ruff check .
python -m ruff format --check .
python -m mypy src/codontrace examples
python -m pytest
python examples/quickstart.py
python examples/causal_replay_demo.py
python examples/quick_factory.py
python examples/custom_action.py
python -m build
python -m twine check dist/*
python -m pip_audit . --progress-spinner off
```

Clean wheel install:

```bash
python -m venv .venv-clean
.venv-clean/bin/python -m pip install dist/*.whl
.venv-clean/bin/python -c "import codontrace; print(codontrace.__version__)"
.venv-clean/bin/python examples/quick_factory.py
.venv-clean/bin/python examples/custom_action.py
```

Do not publish to TestPyPI until the real CI run is green on the intended tag.

## Initialization examples

Run these after the normal Core and Extensible Core examples:

```bash
python examples/profiled_agents.py
python examples/lineage_seeded_agents.py
```
