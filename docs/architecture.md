# Architecture — v0.3 series

The library is a read-only presentation layer. A caller-selected .ipynb file is admitted, parsed and normalized; cells are rendered in order and adapted to native marimo or static HTML. No Jupyter kernel, execution or conversion on disk is involved.

```text
read_ipynb / render_html
    -> loader (path, JSON, nbformat, limits)
    -> reader (cell order, visibility, presentation)
    -> registry (saved MIME selection)
    -> renderers (Markdown, code, text, image, table, Plotly)
    -> typed results / HTML
    -> adapters (native marimo / static HTML)
```

| Module | Responsibility |
|---|---|
| loader.py | Bounded reads, JSON admission, historical notebook normalization |
| reader.py | Public rendering entry points, cell sequencing |
| registry.py | Ordered saved MIME selection and fallback |
| renderers/ | Restricted content-specific parsing and rendering |
| models.py | Internal HtmlResult, TableData, PlotlyData |
| adapters/ | Native marimo and static presentation |
| config.py, presentation.py | Frozen public options and presets |
| limits.py | Admission and cumulative presentation accounting |
| diagnostics.py | Optional immutable diagnostic records |
| cache.py | Bounded per-render raster URI cache |

Rich table and Plotly features are opt-in. Default saved MIME priority preserves raster then text. Native Plotly may fall back to saved raster or text; static output does not construct interactive figures. See [API](api.md) and [threat model](security.md). Internal modules and private aliases are not extension contracts.

## Historical architecture note

The following dev0 design describes the foundation before rich rendering and limits were introduced; deferred features in that note are now implemented in the v0.3 series.

The public read_ipynb API and static render_html helper retain their signatures. The reader orchestrates cell order and visibility; loader owns the existing path and nbformat boundary. Markdown, code fences, raster validation and text rendering live in separate modules. Saved stream/error outputs dispatch by output type; display bundles dispatch through an immutable ordered registry. Both static and native paths use the same registry. Raster priority remains PNG, JPEG, GIF, WebP, then text/plain; a rejected raster falls through. Unknown MIME types never pass through. No notebook code runs.

Renderer contract: MIME tuple plus callable returning HTML string or None (rejected). Internal only; no runtime plugin loading. Unexpected exceptions propagate as before. A typed presentation model and native rich components will be introduced when needed, not prematurely in this behavior-preserving refactor. Existing private helper aliases remain in reader for tests; tests patch image size at its new owning module.

Security and resource limits are unchanged from 0.2.0. Rich tables, Plotly, new limits and diagnostics are explicitly deferred. Stable tag remains untouched. Release gates: existing regression suite, new registry tests, 90% combined coverage, isolated import, Linux/macOS, Chromium and clean distributions. CI evidence required before declaring parity.
