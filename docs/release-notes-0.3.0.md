# v0.3.0 — private release notes (draft)

Read-only Jupyter notebook previews inside Marimo. No notebook execution or conversion on disk. Existing read_ipynb calls remain compatible.

## Highlights
- Opt-in interactive rectangular saved DataFrame tables and restricted Plotly figures (install optional plotly extra).
- Four presentation presets, image sizing/alignment, collapsible code and outputs, navigation and restricted mathematics.
- Configurable admission and presentation limits, raster validation and per-render bounded caching.
- Structured diagnostic records and static HTML diagnostic API.
- Legacy notebook normalization (v1–v4), verified Linux/macOS/Windows Python compatibility.

## Installation after private release approval
Use the validated wheel in the environment that runs Marimo; install the optional extra for Plotly. No PyPI availability is claimed. See README and docs/api.md.

## Validation
Candidate abbcfc27b1ebfe901536900353787f402a874995: 13 CI jobs, 266 distinct cases, 2054 test executions including 10 independent legend sessions; 96.71% Linux/macOS coverage, 96.02% Windows. Revalidated at 7b27d114a5c1dfa79268cc6c3ebcdf78132783da after test, CI and lint hardening: 13 jobs, 2054 executions, 96.71% Linux/macOS, 96.01% Windows. Owner NLP notebook: 8/8 programmatic renders, 10/10 visual checks, unchanged source. See release-checklist.md and performance.md for evidence. Stable candidate median latency improved 3.6–16.4% in the final Linux comparison vs dev4; peak traced Python allocations fell 92.3–99.83%. Not a universal guarantee or RSS measurement.

## Limitations
Not a sandbox. Restricted MIME, table and Plotly support; arbitrary widget state is not restored. Large raster previews can be slow; native math may request host MathJax CDN asset. Windows path-based checks are not race-proof. Python dependency audit does not cover frontend or OS components. Marimo 0.26.0 specifically tested; other versions not certified. Legend changes made before marimo's MathJax CDN script finishes loading can be reset: marimo 0.26.0 `mo.ui.plotly` re-applies the original figure at that point (identified after release; see README known limitation). A second click works. Existing pytest warning remains.

## Release governance
Draft only; no merge, tag, release creation, visibility change or upload authorized. Prefer a merge commit preserving the benchmark baseline commit in main ancestry. Confirm the final documentation commit and checks before merge; validate main before tagging. No public publication without separate approval.
