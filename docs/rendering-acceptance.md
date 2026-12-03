# Rendering acceptance checklist

Run `python -m pytest -v`, then `marimo edit examples/viewer.py` and open the real Newegg notebook. Compare against the original mo.md-based viewer in the same browser and theme.

- [ ] H1/H2/H3 hierarchy, paragraph spacing, bold and italic
- [ ] Ordered lists (including non-one start), nested bullets and indentation
- [ ] Local image renders at the original position; aspect ratio and narrow viewport
- [ ] Raster attachments and saved raster plots render
- [ ] Python code fences are highlighted; literal backticks and HTML stay inert
- [ ] Plain text outputs are separated from source
- [ ] Light and dark theme readability
- [ ] Source notebook unchanged; no execution
- [ ] Unsafe paths and remote image requests blocked

Known limitations: sanitized HTML pipeline may not preserve all Markdown extensions (including math); no interactive outputs, raw HTML, SVG or remote images. These are manual acceptance criteria, not completed browser tests.
