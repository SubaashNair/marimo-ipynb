# v0.3.1 proposed first public release — PRE-5

Status: candidate prepared, not accepted or published. Keep PR #4 draft and repository private.

## Recorded acceptance
- [x] PRE-0 owner accepted both Gitleaks scans for reviewed snapshot, 7/7 IP declarations and all five manual privacy/IP categories. Owner evidence, not independent legal certification. See public-release-audit.md.
- [x] PRE-1 and PRE-2 quality workflows passed (47262906555, 47272158203).
- [x] PRE-3 workflow 47292197306 passed all 13 jobs; supply-chain reports inspected and owner licence review accepted.
- [x] PRE-4 owner manual acceptance recorded from conversation; exact scope/results not supplied.
- [x] Candidate version 0.3.1 and distribution smoke version synchronized; no runtime dependency/API changes.

## Automated acceptance gates
- [ ] Exact candidate head CI: all 13 jobs successful, 259 non-browser cases plus 18 browser cases (277 intended, one strict expected upstream failure); preserve all original 267.
- [ ] Review PRE-4 demonstration screenshots (five) and actual three-state Plotly GIF. Workflow 47301171526 failed four Linux lint jobs (six Ruff findings) and EDA visibility assertion; 16 browser passes and one xfail. EDA host existed but Playwright reported hidden; use visible real table cells/columnheader as user-facing assertion, matching existing table tests. Scope B018 suppressions to intentional marimo display expressions only; remove unused import in demo if identified. Ensure gallery upload actually exists in CI. No retry or skip added.
- [ ] Verify 90% combined coverage on all eight Python jobs, strict expected failure behavior, ten reliability sessions, performance comparison.
- [ ] Build 0.3.1 wheel/sdist, Twine strict checks, clean installs base and Plotly, archive allowlist/RECORD/checksums, SBOM/licence inventory and vulnerability audit. Inspect exact candidate artifact contents and compare with prior accepted scope.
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
