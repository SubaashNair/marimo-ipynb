# Compatibility and support boundaries

This document describes tested configurations, not a promise that every combination works.

| Environment | Evidence |
|---|---|
| Linux Python 3.10–3.13 | Full non-browser CI matrix |
| macOS Python 3.13 (uv) | Full non-browser CI |
| Windows Python 3.10 and 3.13 | Full non-browser CI |
| Chromium on Linux | Browser regression and repeated legend tests |
| Marimo 0.26.0 | Pinned compatibility and reliability jobs |
| Marimo 0.26.1 | Resolved in latest main distribution/audit job |

Latest validated main before PRE-1: b1b1847, workflow 47244412342, 13 jobs successful; 254 non-browser cases per environment and 12 browser passes plus one strict expected failure. The package requires Python >=3.10; no claims for untested newer versions. Windows browser UI and other browsers have not been certified. Marimo is not version-pinned in runtime metadata; older versions and all dependency minimum combinations have not been validated. PRE-3 will review the dependency floor using evidence, not guesswork.

Notebook versions 1–4 are normalized in memory. Saved outputs must be supported MIME representations; original datasets and live state are not recovered. For exact public options see [API](api.md). For limitations including MathJax and filesystem checks see [security](security.md). For install problems see [user guide](user-guide.md).
