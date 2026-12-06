# Development guide

From an authorized checkout, create and activate a virtual environment (see README). Use uv or pip in a pip-enabled environment.

```bash
uv pip install -e ".[test,qa,release]"
python -m compileall -q src tests examples scripts
python -m ruff check src tests examples scripts
python -I -c "from marimo_ipynb import read_ipynb"
python -m pytest -v --ignore=tests/browser --cov=marimo_ipynb --cov-report=term-missing
python -m playwright install chromium
python examples/generate_benchmark.py
python -m pytest tests/browser -v --browser chromium
python -m build
python -m twine check --strict dist/*
python scripts/check_distribution.py
```

Keep the 90% statement+branch coverage gate. The strict expected failure documents the upstream Marimo legend reset, not a passing interaction. Use synthetic fixtures; never commit private notebooks or UAT reports. Distribution checks are local validation, not publication. Do not upload packages or create release tags as part of development.

Project layout: src/marimo_ipynb/ library, tests/ Python and browser regression tests, examples/ synthetic notebooks and viewers, scripts/ build checks and benchmarks, docs/ reference and engineering records. See [architecture](architecture.md), [testing strategy](testing-strategy.md), [contribution policy](../CONTRIBUTING.md).
