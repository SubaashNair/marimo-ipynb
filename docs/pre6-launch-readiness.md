# PRE-6 — launch readiness and authorization

Status: preparation only. PR #4 stays draft; repository private. Technical acceptance applies to 96bde2a and workflow 47303428291. See public-release-checklist-0.3.1.md for evidence. No automatic publish workflow added.

## A. Before merge (owner and exact-head gates)

- [ ] Confirm documentation-only changes, final PR diff, current base/head and successful exact-head workflow. Preserve 277 distinct tests, 90% coverage, 13 jobs and benchmark baseline ancestry.
- [ ] Refresh authenticated audit mirror; inventory all fetched refs and reachable commits; run redacted Gitleaks with --all -m --full-history. Reconcile count discrepancy or explain from observed patch coverage; review changed notebooks/images/docs and artifacts since PRE-0 owner audit. Record refs, tool version, counts and exit status, not secrets/raw reports.
- [ ] Review [repository settings](https://github.com/SubaashNair/marimo-ipynb/settings), [branch rules](https://github.com/SubaashNair/marimo-ipynb/settings/rules), [Actions permissions](https://github.com/SubaashNair/marimo-ipynb/settings/actions), [security](https://github.com/SubaashNair/marimo-ipynb/security), and [environments](https://github.com/SubaashNair/marimo-ipynb/settings/environments). Verify least privilege, appropriate review/required checks, private vulnerability reporting, conduct contact and publishing environment. Actual settings not verified here; features may depend on plan/visibility. Do not change settings without owner approval.
- [ ] Confirm normalized PyPI project name marimo-ipynb availability and authenticated account ownership/ability to register; public lookup alone does not prove availability. Review [PyPI account](https://pypi.org/manage/account/) and [publishing settings](https://pypi.org/manage/account/publishing/). Review Trusted Publishing design in packaging-engineering.md; do not register publisher or enable upload without separate approval.
- [ ] Decide whether to embed approved gallery images or keep reproducible examples and CI links; review README public wording, compatibility scope and release notes. No claim of public availability.
- [ ] Explicit owner approval to merge exact head only. Do not treat previous audit or technical acceptance as merge approval.

## B. After separately authorized merge

- [ ] Verify main commit, all 13 jobs, 277 cases, 90% coverage, actual release archives and checksums, SBOM/audit, gallery and performance. Repeat final ref/content checks if changed.
- [ ] Confirm version metadata 0.3.1 and release notes; record actual main SHA and artifact hashes. Do not assume PR build bytes equal main build bytes.
- [ ] Explicit separate authorization for tag v0.3.1 and GitHub release, with exact main SHA and approved artifacts.

## C. Public launch (separate authorization required)

- [ ] Explicit approval to change visibility; review implications for history, PR/issues, workflows/artifacts, forks and settings.
- [ ] Confirm actual PyPI namespace, ownership and protected Trusted Publishing configuration, including exact repository/workflow/environment. Prefer short-lived OIDC credentials; no tokens committed. Publishing workflow not enabled by this document.
- [ ] Explicit approval for PyPI upload of exact verified artifacts. Verify package metadata, downloads and clean install after publication; record published URLs and hashes.
- [ ] If any gate fails, stop publication and record remediation. No destructive history changes, release deletion or version reuse without separate review.

## Evidence boundaries

Owner manual PRE-0 acceptance is not independent legal certification. Prior scan discrepancy, final ref scan, settings, namespace and dependency lower bounds are not closed by CI. MathJax strict expected failure remains. No public launch authorization is implied.
