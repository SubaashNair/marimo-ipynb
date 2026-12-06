# marimo-ipynb 0.3.2, proposed first PyPI release

Unreleased candidate. Read-only Jupyter notebook previews within marimo, including saved Markdown, code, text and raster outputs, optional interactive tables and restricted Plotly figures, presentation presets and diagnostics. Notebook code is not executed or rewritten.

This maintenance candidate includes the publishing security fix from PR #5: PyPA publishing action v1.14.3 is pinned to commit 7245906fb61fa33a13554f9d5fb856fe61758086, addressing GHSA-5xjx-3w67-w9x9. It retains the existing renderer behavior, runtime requirements, protected environment and artifact provenance checks.

The existing v0.3.1 GitHub tag and release remain unchanged. Their affected publishing workflow must not be used for upload. The new version is prepared to avoid changing an existing release reference.

Known limitation: the upstream MathJax initialization race can reset an early Plotly legend click. The strict expected-failure test remains; no production fix is claimed. See compatibility.md and security.md for tested scope and boundaries.

The 0.3.2 candidate requires its own exact-head and post-merge CI, CodeQL, archive and installation evidence. Merge, tag/release creation, validation dispatch and PyPI publication each require separate owner approval. No public PyPI availability or publication date is claimed.
