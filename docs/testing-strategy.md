# Testing strategy — historical baseline and current gates

Current gates are documented in [development](development.md) and [compatibility](compatibility.md). The original baseline below describes early development and is retained as historical context, not the current coverage matrix.

## Local quality gates

```bash
uv pip install -e ".[test,qa]"
python -m compileall -q src tests examples
python -m ruff check src tests examples
python -m pytest -v --ignore=tests/browser
python -m playwright install chromium
python -m pytest tests/browser -v --browser chromium
python -m pytest tests/test_performance.py -s
```

CI runs on Linux Python 3.10–3.13, with Chromium on 3.13, and a macOS uv-managed Python 3.13 job. Editable installs are checked with isolated Python before pytest, which no longer injects src. Coverage combines statements and branches and must reach 90%. Ruff initially checks syntax and undefined names, not formatting compliance. Browser tests start a local headless marimo server and inspect real DOM and decoded images at desktop and narrow viewport sizes with emulated OS color preferences. They capture screenshots and failure traces; no golden-image comparisons or explicit marimo theme switching yet. Math DOM selectors, full syntax highlighting verification, large notebook browser scrolling, visibility toggles and comprehensive network policy tests remain future work. Performance measurements cover static HTML rendering and Python allocations only, not browser memory or latency. No timing threshold until a baseline is established.

The security checks are regression tests, not a sandbox or security audit. Keep the PR in draft until actual CI results and manual visual acceptance have been reviewed. Branch protection must be configured separately by the repository owner.
