# marimo-ipynb

Preview existing Jupyter notebooks inside marimo — without executing their cells, converting their files, or rewriting the original notebook.

Designed for educators sharing saved lesson materials, data scientists reviewing analyses, and teams migrating gradually from Jupyter to marimo.

**Availability:** v0.3.2 is the proposed first PyPI release and is not yet published. The existing v0.3.1 GitHub tag and release are retained for history; their publishing workflow is affected by an upstream advisory and must not be used for upload. See [publishing runbook](docs/publishing-runbook.md). Independent project, not an official marimo API.

## What can I do?

- Display Markdown, highlighted code, saved stdout/stderr, exceptions and raster plots.
- Opt into interactive saved DataFrame tables and supported Plotly figures.
- Present notebooks using teaching, compact or report layouts, with collapsible cells and a table of contents.
- Inspect rendering diagnostics and resource usage without rerunning notebook code.
- Render static HTML fragments when native interactive widgets are unnecessary.

## Quick start

Requires Python 3.10 or newer; see the [tested compatibility matrix](docs/compatibility.md). For now, obtain an authorized local checkout of this repository. Run these commands from its root.

With uv (macOS/Linux):

```bash
uv venv
source .venv/bin/activate
uv pip install -e .
python -m marimo edit
```

With Python venv (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m marimo edit
```

In a marimo notebook cell, import the viewer and leave the display object as the last expression:

```python
from marimo_ipynb import read_ipynb

read_ipynb("examples/rich_tables.ipynb")
```

This uses a bundled synthetic notebook. Replace the path with your own trusted .ipynb file. Paths resolve from the working directory; relative images resolve from the original notebook's directory. The viewer does not launch a Jupyter kernel.

### Show only lesson instructions

```python
read_ipynb("examples/rich_tables.ipynb", show_code=False, show_outputs=False)
```

Markdown and raw text cells remain visible. Code and saved outputs can be hidden independently.

### Interactive saved tables

```python
from marimo_ipynb import RenderOptions

read_ipynb(
    "examples/rich_tables.ipynb",
    options=RenderOptions(rich_tables=True, table_page_size=10),
)
```

Supported rectangular saved tables offer search, sorting and pagination. These are saved snapshots, not reconstructed original DataFrames.

### Interactive Plotly and presentation presets

Install the optional extra in the same environment:

```bash
uv pip install -e ".[plotly]"
```

Or use `python -m pip install -e ".[plotly]"` in a pip-enabled virtual environment.

```python
from marimo_ipynb import PresentationOptions

read_ipynb(
    "examples/presentation.ipynb",
    options=RenderOptions(
        rich_tables=True,
        interactive_plotly=True,
        presentation=PresentationOptions.preset("teaching"),
    ),
)
```

Available presets: default, teaching, compact, report. Interactive charts require compatible saved Plotly JSON; otherwise saved raster or text is used when available.

### Diagnostics

In one cell:

```python
from marimo_ipynb import read_ipynb_with_diagnostics

result = read_ipynb_with_diagnostics(
    "examples/rich_tables.ipynb",
    options=RenderOptions(rich_tables=True),
)
result.content
```

In another cell:

```python
result.diagnostics.to_records()
```

Diagnostics describe rendering decisions, Python-side timing and charged presentation bytes, not browser rendering performance or total memory. The result content contains the notebook's saved content; diagnostic records do not include notebook text or paths.

## Jupyter or marimo-ipynb?

| Task | Jupyter | marimo-ipynb |
|---|---|---|
| Edit and execute notebook cells | Yes | No |
| Recompute analysis | Yes, with an appropriate kernel | No |
| View existing saved outputs | Yes | Supported subset |
| Display an ipynb inside marimo | Not its primary purpose | Yes |
| Search/sort saved tables | Depends on installed output/widgets | Opt-in, supported snapshots |
| Keep source notebook unchanged | Depends on user actions | Read-only renderer |

This package complements Jupyter; it is not a replacement for JupyterLab or a notebook converter.

## Supported content

| Content | Support |
|---|---|
| Markdown, headings, lists, tables, emphasis | Supported |
| Code cells and top-level fences | Native highlighting for selected languages |
| PNG, JPEG, GIF, WebP | Bounded local images, attachments and saved outputs |
| Saved stdout, stderr and exceptions | Supported |
| Mathematics | Restricted TeX subset; native only |
| Rectangular Pandas HTML / dataresource tables | Opt-in |
| Plotly scatter, bar, histogram, box, heatmap | Restricted saved JSON, optional extra |
| Arbitrary widgets | Saved text/raster fallback where available |
| Raw active HTML, SVG, remote images | Not directly rendered |

## Demonstration gallery

Explore five synthetic examples in the [demonstration gallery](docs/demo-gallery.md): quick start, retail EDA, interactive Plotly, teaching and diagnostics. Browser-generated captures are reviewed before inclusion.

## Try the included examples

From the repository root, with the optional Plotly extra installed:

```bash
python -m marimo edit examples/rich_table_viewer.py
python -m marimo edit examples/plotly_viewer.py
python -m marimo edit examples/presentation_viewer.py
```

Run each command separately. For the broader synthetic rendering benchmark, first run `python examples/generate_benchmark.py`, then `python -m marimo edit examples/benchmark_viewer.py`.

## Safety and known limitations

Only preview trusted notebooks and directories. The viewer does not execute notebook code, but it is **not a security sandbox**. Resource limits, restricted image paths and MIME validation reduce specific risks; they do not guarantee safety against hostile inputs.

Marimo's native math and Plotly frontend may load a MathJax CDN script. In Marimo 0.26.0, a legend change made before that script becomes ready can be reset when the original figure is reapplied. Wait for chart initialization or repeat the affected interaction. This upstream limitation is reproduced by a strict expected-failure browser test; it has not been fixed in the renderer. Static HTML does not add a remote mathematics engine.

Large raster previews may be slow. Native interactive widgets and arbitrary saved widget state are not reproduced by static HTML. Other Marimo versions and lower dependency bounds are not certified merely because installation succeeds.

See [security boundaries](docs/security.md), [compatibility](docs/compatibility.md) and [user guide / troubleshooting](docs/user-guide.md).

## Documentation

| Guide | Contents |
|---|---|
| [User guide](docs/user-guide.md) | Rich outputs, presets, limits, diagnostics, troubleshooting |
| [Public API](docs/api.md) | Function signatures and configuration |
| [Compatibility](docs/compatibility.md) | Tested environments and limitations |
| [Architecture](docs/architecture.md) | Rendering pipeline and module boundaries |
| [Development guide](docs/development.md) | Setup, tests, builds |
| [Performance evidence](docs/performance.md) | Measured latency and Python allocations |
| [Changelog](CHANGELOG.md) | Release history |

## Contributing and licence

Licensed under the [MIT License](LICENSE). See [contribution guidelines](CONTRIBUTING.md), [code of conduct](CODE_OF_CONDUCT.md), [support](SUPPORT.md), [security policy](SECURITY.md) and [maintenance policy](docs/maintenance.md). The repository remains private during public-release preparation.
