# Public API — 0.3.0rc1

The following interfaces are frozen for the 0.3.0 release candidate. Internal modules and private helpers are not compatibility promises.

## Render functions

- `read_ipynb(path, *, show_code=True, show_outputs=True, options=None)` returns a native Marimo display object.
- `read_ipynb_with_diagnostics(path, *, show_code=True, show_outputs=True, options=None)` returns RenderResult with native content.
- `render_html_with_diagnostics(path, *, show_code=True, show_outputs=True, options=None)` returns RenderResult with string content.
- `marimo_ipynb.reader.render_html(path, *, show_code=True, show_outputs=True, options=None)` is the existing static HTML entry point, retained at its original import path.

Paths accept strings or pathlib.Path, resolved against the current working directory; relative images resolve against the notebook directory. No execution or source rewrite. Code and saved output visibility are independent; raw cells and Markdown remain visible. Invalid input, missing files and resource violations raise rather than returning partial diagnostics.

## RenderOptions

Frozen dataclass, ordered fields: rich_tables=False, table_page_size=20 (1–100), interactive_plotly=False, limits=ResourceLimits(), presentation=PresentationOptions(), cache_images=True. The old positional prefix is preserved. Rich outputs are restricted saved snapshots, not recovered live state. Plotly needs the optional plotly extra. Defaults retain legacy rendering with bounded internal caching.

## PresentationOptions

Frozen fields: image_width="100%" (1–100% or 1–9999px), image_alignment="left" (left/center/right), collapse_code=False, collapse_outputs=False, show_toc=False, show_cell_numbers=False, cell_spacing=1 (0–8), enhanced_math=False. Presets default, teaching, compact, report. Default path preserves legacy appearance; native and static HTML differ in widgets, math and spacing. Heading IDs are per-render and not stable external URLs.

## ResourceLimits

Positive integer fields and defaults: notebook_bytes=104857600, max_cells=5000, outputs_per_cell=100, json_depth=32 (maximum 128), json_nodes=2000000, aggregate_bytes=52428800, image_max_dimension=8192, image_max_pixels=25000000, image_max_frames=100, image_max_total_pixels=50000000. Independent fixed raster payload limit 10 MiB. ResourceLimitError derives from ValueError. Oversized/invalid raster and rich output representations generally fall back; cumulative budget or admission violations abort. See security.md for exact accounting scope.

## Diagnostic records

All are frozen dataclasses; content itself is not guaranteed immutable.

- RenderResult: content, diagnostics.
- RenderDiagnostics: seconds, load_seconds, cells, outputs, resources, cache; to_records() returns output dictionaries with reason strings.
- CellDiagnostic: cell, kind, status, seconds, presentation_bytes.
- OutputDiagnostic: cell, output, selected_mime, status, reasons, seconds.
- ResourceUsage: notebook_bytes, presentation_bytes, presentation_limit.
- CacheStats: hits, misses, evictions, retained_bytes, entries.

Cell and output numbers are one-based. Cell status rendered/hidden describes visibility; output status rendered/fallback/rejected/hidden describes MIME selection, not browser success. Stream/error use their output kind as selected_mime. DiagnosticCode values: rendered, hidden_by_option, unsupported_mime, feature_disabled, invalid_image, invalid_table, invalid_plotly, optional_dependency_missing, fallback_selected. Reasons are coarse, not exhaustive. Timings are Python-side wall clock; bytes represent charged content, not process RSS or exact native DOM size. No original content or paths in diagnostic records, but RenderResult.content itself contains notebook content. Cache stats reflect retained entries at end of one render.

## Example

```python
from marimo_ipynb import read_ipynb_with_diagnostics, RenderOptions, PresentationOptions
result = read_ipynb_with_diagnostics("analysis.ipynb", options=RenderOptions(
    rich_tables=True, interactive_plotly=True,
    presentation=PresentationOptions.preset("teaching")))
result.content
# In a separate Marimo cell:
# result.diagnostics.to_records()
```
