# Verified development baseline

Evidence recorded from the user's macOS terminal screenshots and GitHub Actions results for dev3 (commit 2ae376f0b25570ee6bb46756d0abff0112b7ad2d; empty retry commit).

## Local macOS, Python 3.13.9

- 18 non-browser tests passed in 1.29 s.
- 2 Chromium tests passed in 6.19 s, with one pytest deprecation warning.
- Performance test (already counted in the 18): 100-cell static render in 0.401 s, peak traced Python allocations 2,069,593 bytes, generated HTML 386,121 bytes.
- The warning refers to a session-scoped base_url fixture; precise dependency ownership remains unverified.
- Static render metrics are not end-to-end browser latency or total process memory.

## Remote Linux

- Pull request workflow 47050475074: 5/5 jobs successful.
- Push workflow 47050473184: 5/5 jobs successful.
- Each includes Python 3.10, 3.11, 3.12, 3.13 compilation, Ruff and pytest, plus Chromium browser tests.
- Links: https://github.com/SubaashNair/marimo-ipynb/actions/runs/47050475074 and https://github.com/SubaashNair/marimo-ipynb/actions/runs/47050473184

These are dev3 results, not evidence for rc1. Coverage, distribution validation and the revised workflow are pending new execution.
