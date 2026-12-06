# Changelog

## 0.3.2 (unreleased PyPI candidate)

- Prepare a new release version while retaining the existing v0.3.1 GitHub tag and release unchanged.
- Include the SHA-pinned PyPA publishing action v1.14.3 fix for GHSA-5xjx-3w67-w9x9, merged in PR #5.
- Synchronize package metadata and the distribution installation smoke check at 0.3.2.
- Retain renderer behavior, runtime dependencies and explicit merge, tag/release, validation dispatch and publication gates. No PyPI upload authorized.

## 0.3.1 (2026-12-06, GitHub release only; not published to PyPI)

- Preserve the existing GitHub release for history. Its publishing workflow uses the affected PyPA action v1.14.0 and must not be used for upload. Superseded for planned PyPI publication by the 0.3.2 candidate.

- Prepare public onboarding, contribution and security policies, compatibility guidance and five synthetic notebook demonstrations.
- Add package discovery metadata, archive member and wheel RECORD validation, licence inventory and CycloneDX dependency SBOM generation.
- Add ten demonstration regression cases and actual browser capture pipeline. Retain existing public API, runtime requirements and 90% coverage gate.
- Record owner privacy/IP and licence review and Gitleaks evidence; final launch gates remain separate.

- Identify the intermittent legend failure: marimo 0.26.0 `mo.ui.plotly` re-applies the original figure when its MathJax script loads, resetting earlier legend changes. Documented as a known limitation.
- Replace the legend test's re-click recovery with synchronisation on MathJax readiness and a single click; add a controlled late-MathJax race test as a strict expected failure. The reliability gate runs both.

## 0.3.0 (2026-12-03, private GitHub release)

- Consolidate rich saved tables and Plotly, presentation presets, bounded admission, raster caching and diagnostics from development milestones below.
- Retain frozen RC1 public API and legacy notebook normalization.
- Add repeated browser reliability gate and local owner acceptance procedure. Validated candidate: 13 CI jobs, 266 distinct tests, 10 independent legend sessions, owner UAT 8/8 renders and 10/10 visual checks. See docs/release-checklist.md and docs/performance.md.
- Harden CI after acceptance: Plotly legend test re-applies a toggle lost to a chart re-render, actions pinned to commit SHAs, pip caching, broader ruff rules. Revalidated at 7b27d11 (13 CI jobs, 2054 executions).
- Known limitations: restricted MIME support, large raster latency, host MathJax network requests, Windows path-based filesystem checks, intermittent legend interaction observed in RC1 (cause identified after release, see Unreleased). No sandbox guarantee.


## 0.3.0rc1 (unreleased)

- Freeze public interfaces and add API contract and historical notebook tests.
- Add representative saved Pandas/Plotly notebook fixtures and Windows CI.
- Expand clean distribution checks to diagnostic APIs and optional Plotly extra.
- Document verified performance evidence, threat boundaries and release checklist.

## 0.3.0.dev5 (unreleased)

- Opt-in immutable diagnostic reports and structured MIME decisions.
- Bounded incremental notebook reads and per-render raster cache.
- Paired reproducible dev4/dev5 performance comparisons.

## 0.3.0.dev4 (unreleased)

- Typed presentation settings and four presets.
- Optional image sizing/alignment, collapsible code/output, cell labels, spacing, heading index and safe multi-span math.
- Static and native presentation regression tests.

## 0.3.0.dev3 (unreleased)

- Configurable notebook admission and cumulative presentation limits.
- Strict JSON validation, bounded local image reads and stronger Markdown attributes.
- Security regression tests and dependency audit CI job.

## 0.3.0.dev2 (unreleased)

- Opt-in native Plotly rendering from strictly restricted saved JSON.
- Optional Plotly extra, typed PlotlyData, safe static and missing-dependency fallback.
- Add chart validation and browser legend regression tests.

## 0.3.0.dev1 (unreleased)

- Opt-in rich saved tables, typed output values and native/static adapters.
- Bounded dataresource JSON and rectangular Pandas HTML extraction; safe fallback.
- Native pagination/search/sorting; no Plotly or download feature.

## 0.3.0.dev0 (unreleased)

- Extract existing Markdown, code, raster and text rendering into modules.
- Add ordered internal MIME registry and shared notebook loader.
- Preserve public API and legacy output priority; no rich table or Plotly support yet.

## 0.2.0 (release preparation)

- Adopt MIT licence and SPDX package metadata.
- Enforce 90% combined statement and branch coverage; remove pytest source path injection.
- Verify editable imports in isolated Python before tests; add macOS uv compatibility job.
- Modernize GitHub Actions to Node 24-based versions.
- Document macOS hidden .pth flag recovery and external-directory usage.
- Retain RC2 rendering API and behavior.

## 0.2.0rc2 (unreleased)

- Add regression coverage for invalid images, size limits, attachment fallback, file access failures, unsupported notebook extensions and restricted math.
- Reject malformed non-byte image payloads safely.
- Include release scripts in compilation and lint checks.

## 0.2.0rc1 (unreleased)

- Add coverage reporting to Python CI jobs.
- Build and validate wheel and source distribution, including isolated installs of both.
- Limit automatic push workflows to main; pull requests continue to run quality checks.
- Document supported features, known limitations, security and contribution process.
- Temporarily constrain pytest to <10 pending fixture-deprecation compatibility investigation.

## 0.2.0.dev3

- Python 3.10–3.13 Linux quality matrix and Chromium browser checks.
- Security regression tests and static rendering performance measurement.

## 0.2.0.dev2

- Restricted math rendering, native top-level code fences, strikethrough, table alignment and saved output labels.
- Correct parser syntax and native dispatch.

## 0.2.0.dev1

- Reproducible synthetic rendering benchmark and 100-cell stress fixture.

## 0.2.0.dev0

- Native marimo layout and Markdown styling.

## 0.1.0

- Initial read-only viewer, relative images, embedded raster attachments and saved output support.
