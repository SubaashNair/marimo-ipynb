# Compatibility benchmark

## Run

Install the test extra, generate fixtures, run pytest and launch the benchmark viewer:

    uv pip install -e ".[test]"
    python examples/generate_benchmark.py
    python -m pytest -v
    marimo edit examples/benchmark_viewer.py

Generated notebooks/assets are ignored by Git; the generator is the source of truth. No student data or external URLs are fetched. The large fixture has 100 cells and repeated raster images. It is a stress case, not a measured performance claim.

## Manual acceptance matrix

| Case | Expected behavior | Status |
|---|---|---|
| H1–H6, paragraphs, quote, emphasis | Native hierarchy and spacing | Pending |
| Nested lists, ordered start at 3 | Correct nesting and numbering | Pending |
| Markdown table | Readable cells; alignment may be lost | Pending |
| Local PNG/JPEG/GIF/WebP | Four visible images, correct order and ratio | Pending |
| Attachment | Visible chart | Pending |
| Python code | Highlighted, no execution | Pending |
| SQL/Bash Markdown fences | Inspect styling; highlighting not guaranteed | Exploratory |
| Saved stdout/error/raster | Visible separate outputs | Pending |
| DataFrame MIME bundle | Plain-text fallback | Expected limitation |
| Plotly MIME bundle | Plain-text fallback | Expected limitation |
| LaTeX/strikethrough | Inspect; not guaranteed by current parser | Exploratory |
| Traversal/remote image | Unavailable placeholder | Pending |
| Raw HTML/script and HTML-only outputs | Inert; no script execution | Pending |
| Visibility toggles | Hide code and/or outputs independently | Pending |
| Light/dark, narrow viewport | Readable, no unexpected clipping | Pending |
| Large fixture | Record render latency and memory; no threshold yet | Exploratory |

For each theme, capture screenshots and record Python/marimo versions, viewport, pass/fail and actual behavior. Compare with the Newegg notebook. Automated tests do not replace browser checks. Never execute the benchmark notebook to generate its outputs; the generator supplies synthetic saved outputs.
