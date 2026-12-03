# 0.3.0rc1 release checklist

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
- [ ] Owner reviews a representative real notebook locally.
- [x] Review Windows filesystem fallback limitations, native MathJax CDN, large raster latency and pytest warning.
- [ ] Owner explicitly accepts RC1.
- [ ] Separate approval for merge, tag and any publication.

Repository stays private. No merge, tag, GitHub release or PyPI upload is authorized. Build artifacts are private CI artifacts only. Windows tests exercise the Python renderer, not Windows browser UI. Marimo 0.26.0 is pinned in one compatibility job; older versions are not certified.

RC1 commit 8b82926: workflow 47100358868 all 12 jobs green on rerun, 266 distinct tests; first attempt legend test failed, rerun passed without changes. Original coverage 96.71% Linux/macOS and 96.02% Windows. Root cause unknown. Final candidate validation is separate.

- [ ] Ten independent legend sessions pass without retry.
- [ ] Stable 0.3.0 candidate metadata and clean distribution CI verified.
- [ ] Owner UAT report and visual acceptance confirmed (see owner-uat.md).
