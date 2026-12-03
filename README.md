# marimo-ipynb

Read-only previews of existing Jupyter notebooks inside marimo, without conversion, code execution or rewriting the source file.

**Status:** private release candidate 0.2.0rc1; not yet published to PyPI. Independent project, not an official marimo API.

## Install from a local checkout

```bash
uv venv
source .venv/bin/activate
uv pip install -e .
```

Install into the same Python environment that launches your marimo notebook. To identify that interpreter, run `import sys; print(sys.executable)` in a marimo cell. If needed, use `uv pip install --python /path/to/python -e /path/to/marimo-ipynb`.

## Usage

```python
from marimo_ipynb import read_ipynb

read_ipynb("Project/Newegg Webscraping Project.ipynb")
```

Use `read_ipynb(path, show_code=False, show_outputs=False)` for project instructions without code or saved outputs. Relative notebook paths resolve from the working directory; local Markdown images resolve from the notebook's directory.

## API

`read_ipynb(path, *, show_code=True, show_outputs=True)` returns a marimo display object. The path accepts a string or pathlib.Path. It does not create editable or executable cells. Raw cells remain visible as text even when code is hidden.

## Compatibility

| Feature | Status |
|---|---|
| Headings, paragraphs, nested lists, emphasis, Markdown tables | Supported |
| Local PNG, JPEG, GIF, WebP and raster attachments | Supported |
| Top-level fenced code and code cells | Native highlighting for selected languages |
| Basic standalone display math and simple inline math paragraphs | Restricted subset |
| Saved stdout, stderr, exceptions, raster plots | Supported |
| Rich DataFrame, Plotly and widget outputs | Plain-text fallback if available |
| Raw HTML, SVG, remote images | Not supported |

Images are restricted to the notebook directory, including resolved symlink targets, and 10 MiB per image. The renderer is not a security sandbox. Only preview notebooks and directories you trust. See [SECURITY.md](SECURITY.md).

## Development and testing

```bash
uv pip install -e ".[test,qa,release]"
python -m compileall -q src tests examples scripts
python -m ruff check src tests examples scripts
python -m pytest -v --ignore=tests/browser --cov=marimo_ipynb --cov-report=term-missing
python -m playwright install chromium
python -m pytest tests/browser -v --browser chromium
python examples/generate_benchmark.py
marimo edit examples/benchmark_viewer.py
```

See [testing strategy](docs/testing-strategy.md), [benchmark](docs/rendering-benchmark.md), and [release checklist](docs/release-checklist.md). The dev3 baseline passed the local macOS suite and the Linux Python 3.10–3.13 and Chromium CI matrix. Release candidate checks must be evaluated separately.

## Licence and contribution

The repository remains private. Licence selection and public distribution are pending owner approval. See [CONTRIBUTING.md](CONTRIBUTING.md).
