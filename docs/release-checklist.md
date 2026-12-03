# 0.3.0 private stable release checklist

- [x] Dev5 accepted: commit 2bb7298, workflow 47098278303, 246 tests, 96.29% coverage, nine successful jobs.
- [x] Public interface inventory and contract tests added; feature freeze.
- [x] Source-based security review and known limitations documented.
- [x] Verified Linux and owner-reported MacBook benchmark evidence documented.
- [x] RC1 version metadata and distribution smoke checks updated.
- [x] Verify all RC1 Python jobs, including Windows and pinned Marimo 0.26.0, with coverage >=90%.
- [x] Verify all 246 prior cases plus added cases; investigate failures or capability-dependent skips.
- [x] Verify Chromium tests and no unexpected network requests.
- [x] Verify clean wheel and sdist installs, base and optional Plotly extra.
- [x] Verify dependency audit and comparative performance reports on RC1.
- [x] Owner reviews a representative real notebook locally.
- [x] Review Windows filesystem fallback limitations, native MathJax CDN, large raster latency and pytest warning.
- [x] Technical RC1 gates verified; owner visual acceptance confirmed on stable candidate.
- [ ] Separate approval for merge, tag and any publication.

Repository stays private. No merge, tag, GitHub release or PyPI upload is authorized. Build artifacts are private CI artifacts only. Windows tests exercise the Python renderer, not Windows browser UI. Marimo 0.26.0 is pinned in one compatibility job; older versions are not certified.

RC1 commit 8b82926: workflow 47100358868 all 12 jobs green on rerun, 266 distinct tests; first attempt legend test failed, rerun passed without changes. Original coverage 96.71% Linux/macOS and 96.02% Windows. Root cause unknown. Final candidate validation is separate.

- [x] Ten independent legend sessions pass without retry.
- [x] Stable 0.3.0 candidate metadata and clean distribution CI verified.
- [x] Owner UAT report and visual acceptance confirmed (see owner-uat.md).

## Final acceptance evidence — 2026-12-03

Validated candidate: `abbcfc27b1ebfe901536900353787f402a874995`, [workflow 47102875160](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47102875160): all 13 jobs successful. 254 non-browser cases in each of eight Python jobs (96.71% Linux/macOS, 96.02% Windows), 12 Chromium cases, ten independent legend sessions without retries. 266 distinct cases, 2054 executions. Clean wheel and sdist base/Plotly installs, Python dependency audit (no known vulnerabilities), paired performance and isolation benchmarks all passed.

Owner-reported local UAT: package 0.3.0, Marimo 0.26.0, representative NLP teaching notebook, 88 cells, 23 outputs, all eight native/static preset renders successful; 184 output instances rendered, no reported fallback/rejection, source unchanged, peak charged presentation 443828/52428800 bytes. Ten visual checks passed: Markdown, highlighting, saved tables, table interactions, saved images/plots, equations, accordions, navigation, saved outputs, readability. No notebook content, path or dataset retained here. No saved Plotly MIME selected in this UAT; Plotly interaction covered by CI.

- [x] Technical and owner UAT acceptance evidence recorded.
- [ ] Documentation-only follow-up commit CI passes; confirm exact head and base before merge.
- [ ] Explicit owner approval to merge (prefer merge commit to retain baseline commit ancestry used by CI).
- [ ] Validate main after merge; separate explicit approval before tag/private GitHub release.
- [ ] Public distribution/PyPI requires separate authorization.

Prior intermittent legend failure remains unexplained; ten independent passes are evidence, not a guarantee. No merge/tag/release authorized by recording this checklist.

## Revalidated head after CI and test hardening — 2026-12-03

Three non-documentation commits followed the acceptance evidence above, so the documentation-only follow-up item no longer described the head:

- `8506619` test: re-apply the Plotly legend toggle when a re-render discards it. The trace of the failed first attempt in workflow 47104699323 showed the click hid the trace, then the chart re-rendered with the original figure. The test now re-clicks every 3 s while the expected state is unmet. No pytest-level retries were added.
- `4ae02b0` ci: actions pinned to commit SHAs, pip caching, local owner UAT and MacBook benchmark outputs ignored.
- `7b27d11` chore: ruff broadened to E4/E7/E9/F/B. Source edits remove unused imports and names and rename one loop variable; the Plotly `Figure()` validation call and private reader test aliases are retained. No intended behavior change.

Validated code head: `7b27d114a5c1dfa79268cc6c3ebcdf78132783da`, [workflow 47118604528](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47118604528): all 13 jobs successful. 254 non-browser cases in each of eight Python jobs (96.71% Linux/macOS, 96.01% Windows), 12 Chromium cases, ten independent legend sessions without retries (10/10). 266 distinct cases, 2054 executions. Clean distributions, dependency audit (no known vulnerabilities) and paired performance benchmarks passed. Owner UAT was performed on `abbcfc2` and was not repeated; the intervening source changes are lint-only.

- [x] Code head `7b27d11` CI verified.
- [ ] This documentation-only commit's CI passes; confirm exact head and base before merge.

