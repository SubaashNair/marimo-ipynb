# 0.3.0rc1 release checklist

- [x] Dev5 accepted: commit 2bb7298, workflow 47098278303, 246 tests, 96.29% coverage, nine successful jobs.
- [x] Public interface inventory and contract tests added; feature freeze.
- [x] Source-based security review and known limitations documented.
- [x] Verified Linux and owner-reported MacBook benchmark evidence documented.
- [x] RC1 version metadata and distribution smoke checks updated.
- [ ] Verify all RC1 Python jobs, including Windows and pinned Marimo 0.26.0, with coverage >=90%.
- [ ] Verify all 246 prior cases plus added cases; investigate failures or capability-dependent skips.
- [ ] Verify Chromium tests and no unexpected network requests.
- [ ] Verify clean wheel and sdist installs, base and optional Plotly extra.
- [ ] Verify dependency audit and comparative performance reports on RC1.
- [ ] Owner reviews a representative real notebook locally.
- [ ] Review Windows filesystem fallback limitations, native MathJax CDN, large raster latency and pytest warning.
- [ ] Owner explicitly accepts RC1.
- [ ] Separate approval for merge, tag and any publication.

Repository stays private. No merge, tag, GitHub release or PyPI upload is authorized. Build artifacts are private CI artifacts only. Windows tests exercise the Python renderer, not Windows browser UI. Marimo 0.26.0 is pinned in one compatibility job; older versions are not certified.
