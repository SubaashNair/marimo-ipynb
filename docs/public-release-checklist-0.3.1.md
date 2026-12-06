# v0.3.1 proposed first public release — PRE-5

Status: technical acceptance for candidate 96bde2a; publication not authorized. Keep PR #4 draft and repository private.

## Recorded acceptance
- [x] PRE-0 owner accepted both Gitleaks scans for reviewed snapshot, 7/7 IP declarations and all five manual privacy/IP categories. Owner evidence, not independent legal certification. See public-release-audit.md.
- [x] PRE-1 and PRE-2 quality workflows passed (47262906555, 47272158203).
- [x] PRE-3 workflow 47292197306 passed all 13 jobs; supply-chain reports inspected and owner licence review accepted.
- [x] PRE-4 owner manual acceptance recorded from conversation; exact scope/results not supplied.
- [x] Candidate version 0.3.1 and distribution smoke version synchronized; no runtime dependency/API changes.

## Automated acceptance gates
- [x] Tested candidate 96bde2a CI: all 13 jobs successful, 259 non-browser cases plus 18 browser cases (277 intended, one strict expected upstream failure); preserve all original 267.
- [x] Review PRE-4 demonstration screenshots (five) and actual three-state Plotly GIF. Workflow 47301171526 failed four Linux lint jobs (six Ruff findings) and EDA visibility assertion; 16 browser passes and one xfail. EDA host existed but Playwright reported hidden; use visible real table cells/columnheader as user-facing assertion, matching existing table tests. Scope B018 suppressions to intentional marimo display expressions only; remove unused import in demo if identified. Ensure gallery upload actually exists in CI. No retry or skip added.
- [x] Verify 90% combined coverage on all eight Python jobs, strict expected failure behavior, ten reliability sessions, performance comparison.
- [x] Build 0.3.1 wheel/sdist, Twine strict checks, clean installs base and Plotly, archive allowlist/RECORD/checksums, SBOM/licence inventory and vulnerability audit. Inspect exact candidate artifact contents and compare with prior accepted scope.
- [ ] Verify final public README and gallery images; approve images for repository inclusion. No mock screenshots.
- [ ] Document tested dependency compatibility; older lower bounds remain unverified; do not claim universal support. No dependency floor change in this candidate.

## Owner and release gates
- [ ] Reconcile remaining one-commit Gitleaks count discrepancy or document why coverage differs; repeat redacted mirror scan on exact approved refs including merge differences and review changed files/assets since owner audit.
- [ ] Verify repository security settings, private vulnerability reporting, branch protection, Actions permissions and protected publishing environment. Confirm public conduct reporting channel.
- [ ] Verify PyPI normalized name availability/ownership in authenticated account; approve Trusted Publishing configuration separately. No executable publishing workflow or publisher registration yet.
- [ ] Review final PR diff and approve exact SHA for merge; preserve benchmark baseline ancestry.
- [ ] After separately authorized merge, validate main and final distributions; repeat final evidence checks if content changes.
- [ ] Separate explicit approvals for tag/GitHub release, public repository visibility and PyPI upload. Do not publish automatically.

Known limitations: upstream MathJax legend reset, strict expected failure, host CDN, restricted MIME and TeX, not a sandbox, Windows path-based fallback, large raster latency, no comprehensive frontend/OS vulnerability audit. Prior owner review is accepted within its scope, not proof of absence of all risks.

## Technical acceptance — 2026-12-04

Validated candidate `96bde2a04f1c0709e13f8dea7175ffc5e8776f5f`, [workflow 47303428291](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291), completed successfully, 13/13 jobs. This evidence applies to that candidate, not to any later documentation commit or final main merge.

- 259 non-browser cases passed in each of eight Python jobs: Linux Python 3.10–3.13, macOS uv, Windows 3.10 and 3.13, pinned Marimo compatibility. Combined statement/branch coverage 96.71% Linux/macOS/pinned Marimo and 96.01% Windows; 90% gate retained. All four Linux Ruff checks passed.
- Chromium: 17 passed, 1 strict expected failure, 1 warning. All five demonstration cases passed. Ten independent legend sessions: each 1 passed and 1 xfailed, no retries; 10/10 successful. 277 distinct cases (259 + 18), 2110 executions (8 × 259 + 18 + 20), 2099 passes, 11 expected failures, zero unexpected failures. The strict xfail exposes the known Marimo MathJax race, not a production fix.
- PRE-4 prior failed run 47301171526 was corrected by narrowly scoped B018 annotations, removal of unused import, actual visible table cell/header checks and explicit gallery upload. No test removed or coverage gate lowered.

### Gallery evidence

[Actual gallery artifact 15826326166](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291/artifacts/15826326166): five 1280 × 900 Chromium PNGs and three-frame looping Plotly GIF (1200 ms/frame). Prior artifact inspection found quick-start saved result 54, four-row native EDA table and controls, revenue/target chart, teaching navigation/math/collapsed code and diagnostics with saved fallback/records. GIF verified both traces, revenue hidden, revenue restored. Minor polish: teaching and diagnostics captures do not cover entire content; final GIF frame includes transient legend tooltip. Accepted as technical visual evidence; no mock screenshots, no binaries embedded in README. Public gallery inclusion/owner approval separate.

### Distribution evidence

[Candidate archives 15826615065](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291/artifacts/15826615065); [archive inventory 15824594636](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291/artifacts/15824594636). CI passed build, Twine strict, isolated base and Plotly-extra installs, pip check, read-only smoke tests, archive allowlist and wheel RECORD. Prior artifact inspection reported independently matching inventory and hashes:

| Archive | Bytes | Regular members | SHA256 |
|---|---:|---:|---|
| marimo_ipynb-0.3.1-py3-none-any.whl | 30054 | 25 | d5200ff7dfa4ae2e1e418f34d86fda62bd50e2bc68a40d4351827d3a35585ab5 |
| marimo_ipynb-0.3.1.tar.gz | 42920 | 43 | 4f5d11f31948f1c5cb06b9f70862a306e7e603824acafe49a9edef5266bb1ad1 |

MIT licence, Python >=3.10, 0.3.1 metadata verified in prior inspection. No notebooks/data/screenshots or unrelated binary paths in inventories. Sdist includes test modules but not their example fixtures; full developer suite is run from checkout, not a self-contained sdist test environment. These hashes identify CI artifacts, not future rebuilt or uploaded archives. Revalidate after authorized merge.

### Supply-chain and performance

[Supply-chain 15826460387](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291/artifacts/15826460387), [dependency audit 15826450031](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291/artifacts/15826450031). CI recorded 42 distributions including project, no known vulnerabilities. Prior inspection reported 41 resolved dependencies with exact normalized name/version agreement across freeze, CycloneDX 1.4 components, vulnerability audit and licence CSV excluding project; zero skipped audits. 27 explicit licence expressions, 15 legacy/classifier rows; owner licence acceptance recorded separately. SBOM has no dependency relationship edges; component inventory only, not complete dependency graph. Audit covers resolved Python Linux environment, not frontend/OS/all platforms/future versions; no independent legal clearance.

[Performance comparison 15826151402](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291/artifacts/15826151402) successful. Prior artifact review reported dev4 baseline → candidate median ms: small 9.59 → 9.15, medium 188.90 → 185.29, large 886.14 → 883.32, repeated raster 113.29 → 113.03. No observed regression in this run; small differences may be measurement noise, no universal latency claim.

PRE-4 technical and PRE-5 candidate engineering gates accepted for tested SHA. Owner PRE-0 audit retained within reviewed scope. Final exact-head validation after this documentation update, final scan/changed-content review, settings, PyPI ownership and explicit authorizations remain open.

See [PRE-6 launch readiness](pre6-launch-readiness.md) for ordered owner approvals and pre/post-merge gates.
