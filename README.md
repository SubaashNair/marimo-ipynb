# marimo-ipynb

Read-only previews of existing Jupyter notebooks inside marimo, without conversion, code execution or rewriting the source file.

**Status:** private 0.3.0 stable-version candidate accepted in technical and owner testing; release approval pending (not released); not published to PyPI. Independent project, not an official marimo API.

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

`read_ipynb(path, *, show_code=True, show_outputs=True, options=None)` returns a marimo display object. The path accepts a string or pathlib.Path. It does not create editable or executable cells. Raw cells remain visible as text even when code is hidden.

## Compatibility

| Feature | Status |
|---|---|
| Headings, paragraphs, nested lists, emphasis, Markdown tables | Supported |
| Local PNG, JPEG, GIF, WebP and raster attachments | Supported |
| Top-level fenced code and code cells | Native highlighting for selected languages |
| Basic standalone display math and simple inline math paragraphs | Restricted subset |
| Saved stdout, stderr, exceptions, raster plots | Supported |
| Saved DataFrame and Plotly representations | Opt-in restricted native rendering; otherwise saved fallback |
| Arbitrary widget outputs | Plain-text fallback if available |
| Raw HTML, SVG, remote images | Not supported |

Images are restricted to the notebook directory, including resolved symlink targets, and 10 MiB per image. The renderer is not a security sandbox. Only preview notebooks and directories you trust. See [SECURITY.md](SECURITY.md).

## Development and testing

```bash
uv pip install -e ".[test,qa,release]"
python -m compileall -q src tests examples scripts
python -m ruff check src tests examples scripts
python -I -c "from marimo_ipynb import read_ipynb"
python -m pytest -v --ignore=tests/browser --cov=marimo_ipynb --cov-report=term-missing
python -m playwright install chromium
python -m pytest tests/browser -v --browser chromium
python examples/generate_benchmark.py
marimo edit examples/benchmark_viewer.py
```

See [testing strategy](docs/testing-strategy.md), [benchmark](docs/rendering-benchmark.md), and [release checklist](docs/release-checklist.md). Dev5 passed 246 distinct tests, nine CI jobs and 96.29% combined coverage. RC1 passed all 12 CI jobs on rerun, with 266 distinct cases. The first legend test failure remains an intermittent reliability concern. Stable candidate passed 13 CI jobs, 266 distinct cases and ten independent legend sessions; owner programmatic and visual acceptance passed. See release checklist for the validated commit and pending final documentation checks.

## Licence and contribution

Licensed under the [MIT License](LICENSE). The repository remains private; PyPI publication is deferred. See [CONTRIBUTING.md](CONTRIBUTING.md).

## macOS: editable installation cannot be imported

If installation succeeds but importing fails, confirm the active interpreter with `python -I -c "import marimo_ipynb; print(marimo_ipynb.__file__)"`. Use `python -v -c "import marimo_ipynb" 2>&1 | grep -E 'pth|editable|Error'` to inspect startup. On macOS, Python may skip .pth files carrying hidden filesystem flags. Inspect flags with `find .venv -name '*.pth' -exec ls -lO {} \\;`.

For a trusted local project virtual environment only, the following repaired the reported issue on macOS with Python 3.13.9:

```bash
chflags -R nohidden .venv
.venv/bin/python -I -c "import marimo_ipynb; print(marimo_ipynb.__file__)"
.venv/bin/python -m marimo edit examples/benchmark_viewer.py
```

Do not apply the flag change to system Python or unrelated directories. This is a manual troubleshooting step, never an automatic library action. If flags recur, try a fresh non-hidden virtual environment or a non-editable install. See [CPython issue #148121](https://github.com/python/cpython/issues/148121). The reason the flags were initially applied was not established.

You may activate the project's environment and navigate to another working directory before launching marimo; notebook and image paths retain their documented resolution rules.

## Experimental rich saved tables (0.3.0.dev1)

Opt in with `from marimo_ipynb import RenderOptions` and `read_ipynb(path, options=RenderOptions(rich_tables=True, table_page_size=20))`. Default behavior remains unchanged. Supports rectangular Pandas HTML snapshots and dataresource JSON schema/records. HTML values stay textual; structured scalar types are preserved except integers outside JavaScript safe range, which become strings. Index and duplicate HTML headers get unique labels. MultiIndex spans, arbitrary HTML, markup-bearing cell text, styled output and malformed or oversized tables fall back to saved raster/plain text. No original dataset recovery. Native table search, sorting and pagination are delegated to Marimo; downloads disabled initially. Plotly has a separate opt-in setting. Run `python -m marimo edit examples/rich_table_viewer.py` for the synthetic fixture.

## Experimental saved Plotly charts (0.3.0.dev2)

Install the optional extra from this checkout with `uv pip install -e ".[plotly]"`. Enable with `RenderOptions(interactive_plotly=True)`. Supports a restricted subset of scatter (lines/markers), bar, histogram, box and heatmap JSON. Only allowlisted properties are reconstructed; default templates are discarded. Unsupported properties, unsupported binary dtypes, maps, animations and external resources fall back to saved raster/text. Static HTML always uses legacy fallbacks. No notebook code is executed. Limits: 50 traces, 100,000 scalar array entries (including coordinates), 5 MiB normalized JSON. This is experimental, not an audited sandbox. Run `python -m marimo edit examples/plotly_viewer.py`.

Dev2 compatibility QA supports bounded little-endian Plotly typed arrays (i1/u1/i2/u2/i4/u4/f4/f8), one-dimensional coordinates and two-dimensional heatmaps, with strict Base64 and shape validation. Common Express axis, legend and hover formatting fields are allowlisted; only `<br>` and empty `<extra></extra>` tags are permitted in hover templates. More complex figures may still fall back.

## Security and limits (dev3)

`RenderOptions(limits=ResourceLimits(...))` configures notebook bytes, cell count, outputs per cell, JSON depth/node count and aggregate presentation bytes. Exceeding limits raises `ResourceLimitError`. See [threat model](docs/security.md). Notebook versions 1–4 are normalized to version 4; no notebook code execution. The library is not a sandbox.

Raster admission also enforces `image_max_dimension=8192`, `image_max_pixels=25_000_000`, `image_max_frames=100`, and `image_max_total_pixels=50_000_000` through `ResourceLimits`. Pillow is now a runtime dependency for restricted-format image probing. Oversized or unrecognized raster representations fall back to text or an unavailable-image marker. This is not full image verification or sandboxing.

## Presentation options (dev4)

Use `RenderOptions(presentation=PresentationOptions.preset("teaching"))` with `PresentationOptions` imported from `marimo_ipynb`. Presets: default, teaching, compact, report. Configure image width (percent or px), alignment, collapse_code, collapse_outputs, show_toc, show_cell_numbers, cell_spacing (0–8) and enhanced_math. Native rendering uses Marimo accordions and safe math; static HTML uses details/summary and retains TeX as text (no remote math scripts). Heading links use unique per-render identifiers; heading navigation depends on host browser/Marimo handling. Defaults preserve legacy rendering. Static presentation charges each serialized fragment, wrapper and separator once; resource limits remain enforced. Run `python -m marimo edit examples/presentation_viewer.py`.

Native Marimo mathematics may load the host frontend's MathJax CDN asset (observed in CI). The library does not guarantee offline native rendering. Static HTML does not add a remote mathematics engine. See [security notes](docs/security.md).

**Known limitation, Plotly legend reset (marimo 0.26.0):** Interactive Plotly charts are rendered with marimo's `mo.ui.plotly`. In marimo 0.26.0 that widget loads MathJax from jsDelivr and, once the script is ready, re-applies a fresh copy of the original figure. Legend changes a user makes before MathJax finishes loading (slow network, cold cache) are silently reset; a second click works. Interactions after MathJax has loaded, or when the CDN is unreachable, are unaffected. This is marimo behaviour this library cannot prevent while it uses `mo.ui.plotly`. The browser test `test_legend_toggle_survives_late_mathjax` reproduces it as a strict expected failure, so CI reports when a marimo release fixes it.

## Diagnostics (dev5)

`read_ipynb_with_diagnostics(path, options=...)` returns a RenderResult with `.content` and `.diagnostics`; `render_html_with_diagnostics` is the static equivalent. Diagnostics include per-cell and saved-output decisions, coarse structured rejection codes, wall-clock timings, admitted bytes and charged presentation bytes, and cache statistics. `diagnostics.to_records()` returns output records without notebook text, arbitrary MIME strings or paths. Admission and resource errors still raise. Timings are Python rendering time, not browser paint time. Raster cache is per render (128 entries, 16 MiB estimated retained URI/key bytes), content-addressed after bounded decoding, and can be disabled with `RenderOptions(cache_images=False)`. Every occurrence is charged and local files are reopened with existing filesystem checks. The cache does not persist across calls. See `scripts/benchmark_rendering.py` and `scripts/compare_benchmarks.py` for paired CI measurements; no universal latency guarantee.

For cache and diagnostics isolation run `python scripts/benchmark_isolation.py --output isolation.json --profile medium-profile.txt --repeats 9`. Includes seeded 768x768 PNG payloads, repeated animated GIFs, rotated benchmark order, and Python cProfile output for the mixed workload. These measurements are not browser latency or statistical significance tests. The ordinary renderer avoids output-level timer calls when diagnostics are disabled.

## Release candidate reference

See [public API](docs/api.md), [performance evidence](docs/performance.md), [security boundaries](docs/security.md), and [0.3.0 release checklist](docs/release-checklist.md). Python 3.10–3.13 and Marimo 0.26.0 are the tested target; Windows Python 3.10 and 3.13 passed RC1 validation. The dependency declaration remains unchanged to avoid an unverified minimum-version claim. Other Marimo versions are not guaranteed. No publication or merge is authorized.

Before release, follow [owner acceptance testing](docs/owner-uat.md). Stable-version metadata does not mean the package has been released.
