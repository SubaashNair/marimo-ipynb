# PRE-0 public release readiness audit — 2026-12-04

Status: preliminary repository audit completed; public launch blocked pending full-history and settings verification. Audited main b1b1847501ed84c6138746bf221544d25fdac71a. Repository private. No change to visibility, version, source, tests, dependencies or publishing permissions.

## Verified evidence
- Main push workflow [47244412342](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47244412342): 13 successful jobs; 254 Python cases per environment, 12 browser passes and one strict expected failure for the Marimo MathJax reset; ten reliability sessions each one pass and one expected failure. 267 distinct cases; 90% coverage gate remains. Linux Python 3.13 96.71%, Windows 3.13 96.01%.
- [Package artifact](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47244412342/artifacts/15792288774): wheel and sdist clean installs (base and Plotly extra), CI validation passed. Archive member inventory and contents not separately inspected in PRE-0.
- [Dependency audit](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47244412342/artifacts/15793975587): pip-audit reported no known vulnerabilities for resolved Python dependencies, including Marimo 0.26.1, Pillow 13.0.0 and Plotly 6.9.0. Not a frontend, OS, license or secret scan.
- MIT LICENSE present; SPDX metadata, Python >=3.10, Python 3.10–3.13 classifiers, setuptools build. Runtime deps marimo, nbformat>=5.7, markdown-it-py>=3, bleach[css]>=6, Pillow>=10. Plotly >=6,<7 optional. Marimo minimum not constrained; compatibility policy needs an explicit evidence-backed floor, not a guessed one. Latest default CI installed 0.26.1; pinned job tests 0.26.0.
- Current CI actions SHA-pinned; contents read permission; no publishing in reviewed quality workflow. No publish.yml at checked path; settings, other workflows and PyPI account/project ownership not verified.
- README, API, security and contributor docs exist; README still says unreleased candidate whereas changelog records private release 2026-12-03. API/security headings still RC1; release notes/checklist retain historical authorization language. Actual release/tag inventory not accessible in this audit. README example uses a named project path: replace with neutral synthetic example.
- CODE_OF_CONDUCT.md, .github/ISSUE_TEMPLATE/bug_report.yml and .github/pull_request_template.md absent at checked paths. Other possible template locations not inventoried.

## Git history and exposure scope
42 main commit records retrieved, messages reviewed for scope; search response supplied no diff text or author email. Attempt at per-commit diff scanning exceeded connector call limit; no complete scan result. Branch comparison: feat/native-rendering-v0.2 behind 30, feat/rich-rendering-v0.3 behind 3, fix/legend-mathjax-race behind 1, each zero ahead; investigate/legend-rerender diverges two commits ahead and two behind. Its two changed files (.github/workflows/legend-investigation.yml and tests/browser/test_legend_investigation.py) were retrieved and screened, as were README, SECURITY, CONTRIBUTING, pyproject and .gitignore. No matches in those seven current files for limited patterns (GitHub/AWS/OpenAI/Slack token shapes, private-key headers, absolute /Users paths). This is not a full secret scan. Investigation scripts record timing/visibility diagnostics; artifacts require review. Existing ignore rules exclude owner-uat.json, *_macbook.json, benchmark-dependencies.txt, virtualenvs and generated benchmarks, but not common .env/key patterns. Ignore rules do not remove history.

## Findings and priorities
| ID | Priority | Finding | Exit evidence |
|---|---|---|---|
| SEC-01 | Blocker | Full Git history secret scan incomplete | Redacted scanner report, all refs; owner reviews any findings and revokes exposed credentials |
| SEC-02 | Blocker | Historical notebooks, datasets, author emails, PR/issues, logs and assets not fully inventoried | Owner-approved privacy and IP review; no private student data or sensitive metadata |
| SEC-03 | High | Common secret file ignores missing; security reporting and support policy not finalized | PRE-2 policy, ignore rules and GitHub private reporting verified |
| PKG-01 | High | PyPI name/ownership, trusted publishing and project environment unverified | Owner verifies name/project, account and OIDC mapping; no upload |
| PKG-02 | High | Archive content/license inventory and compatible dependency floor not independently verified | Inspect wheel/sdist and runtime/transitive license notices; test declared lower bounds or document tested policy |
| DOC-01 | High | Stale private release/candidate language and dev milestone headings | Consistent public-ready README, API, release notes and neutral examples |
| GOV-01 | High | Public contribution and moderation documents incomplete | Code of conduct, contribution and issue/PR templates, maintainer reporting channels |
| QA-01 | Medium | Known upstream legend reset; race test can skip on unavailable CDN; 300 ms settling heuristic | Keep strict xfail, record upstream issue and evidence; distinguish slow timeout from failure; do not claim production fixed |
| CI-01 | High | Settings, branch protection, action policies, secret scanning, release permissions unverified | Owner checks settings, environments and protected release approvals |
| DEMO-01 | Medium | Public demonstration and accessibility review outstanding | Synthetic demo notebooks/screenshots only, no student data |

## Remediation sequence
PRE-0: complete local audit per public-release-local-audit.md and owner settings/metadata review. PRE-1: rewrite onboarding/docs. PRE-2: governance/security policy and contribution templates. PRE-3: package discovery metadata, compatibility policy, SBOM/license review, build archive checks and trusted publishing design (no automatic publish). PRE-4: synthetic examples and screenshots. PRE-5: full tests and dependency/secret scans on exact release head, review upstream status. PRE-6: explicit visibility and separate publishing approval. Keep 267 test cases (266 passes plus expected upstream failure), 90% gate, 13 existing jobs and public API. Do not merge, tag, publish, change visibility or rewrite history without approval.

## Scope limits
No raw Git clone or complete object/ref enumeration, no access to secret values/settings, no full history scanner run, no tag/release asset inventory or independent PyPI account verification. No certification of secret absence. Public launch remains blocked until these are resolved.

## PRE-1 documentation follow-up

Public-oriented README and guides prepared on the same draft branch. DOC-01 remediation is implemented for the primary onboarding/reference docs; review and exact-head CI pending. Historical engineering notes remain labelled as such. SEC-01/SEC-02 and all other open release gates remain outstanding; no security clearance inferred from documentation work.

## PRE-1 validation and PRE-2 governance follow-up

PRE-1 commit 1db77013ff57fd735e6a200f4651b53499bee761, [workflow 47262906555](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47262906555): all 13 jobs successful. Linux 3.13 254 passes, 96.71%; Windows 3.13 254 passes, 96.01%; Chromium 12 passes and one expected failure; reliability 10/10 sessions each one pass and one expected failure; both distributions validated with base and Plotly extra; no known Python dependency vulnerabilities reported. Separate first-time-user walkthrough remains pending.

PRE-2 prepares contributor, conduct, security, support and maintenance policies, GitHub issue/PR templates and common local-secret exclusions. SEC-03 and GOV-01 documentation remediation implemented; owner review, actual private reporting enablement and verification, and template UI validation remain pending. CI-01 settings and SEC-01/SEC-02 history/privacy blockers remain open. No credentials, personal reporting addresses, SLA or security guarantees invented. No source, test, version, dependency, workflow or visibility changes. Exact-head CI pending.

## PRE-3 follow-up

PRE-2 validated all 13 jobs in workflow 47272158203. PRE-3 metadata, archive inspection, private CI licence/SBOM generation and inactive Trusted Publishing design implemented; see [packaging engineering](packaging-engineering.md). Previous actual distributions inspected. New evidence pending CI; PKG-01/PKG-02 remain open for authenticated name/ownership, settings, full licence review and compatibility bounds. SEC-01/SEC-02 remain blockers. No publication authorized.

## PRE-0 supplemental history screening — 2026-12-04

The earlier connector call-limit blocker for main diff screening was addressed by batching requests. Retrieved 42/42 listed main commit diffs (41 nonempty, one empty), including merge diffs; screened for private-key headers, GitHub token prefixes, AWS access-key identifiers, common OpenAI/Slack/Google API token formats, quoted credential assignments and recognizable absolute user-directory paths. Zero pattern matches in these returned texts. This supersedes the earlier incomplete main diff screening only; no assurance of complete diff/blob coverage, binary contents, author metadata, other refs, deleted objects or PR/CI/asset privacy. The full local mirror scanner and manual review remain required. Current main comparison against initial commit enumerated 74 changed paths, including saved example notebooks and a PNG; inspect their contents and historical versions for privacy/IP. No raw secrets or author addresses stored. Existing PR #4 and PRE-1 through PRE-3 work preserved.

PRE-3 workflow 47277289397 completed successfully (13/13 jobs). Archive and licence/SBOM generation job success is not manual licence clearance. SEC-01, SEC-02, CI-01 and unresolved PKG gates remain open. No version/source/test changes in this supplemental audit. Public launch remains blocked.

## PRE-0 owner local mirror scan evidence — 2026-12-04

Owner-provided terminal screenshots confirm a successful authenticated mirror clone (524 objects received), Gitleaks 8.30.1 with --redact=100 and --log-opts="--all", 41 commits reported scanned, approximately 292050 bytes in 84 ms, no leaks found, exit status 0 and independent JSON findings count 0. The mirror inventory reported 46 reachable commits, 13 refs, main b1b1847501ed84c6138746bf221544d25fdac71a. The five-commit difference is recorded without assuming its cause; exact scanned ref SHAs and patch coverage were not independently established. No raw report, temporary path, credentials or screenshots committed.

SEC-01 automated mirror scan: passed for the owner-scanned snapshot; repeat against exact approved release refs before public launch and reconcile coverage/inventory. This supersedes the earlier absence of a local scanner run. SEC-02 manual privacy/IP review (including binary assets, historical notebooks, author metadata, PRs, logs and release assets), CI-01 settings verification and outstanding PKG gates remain open. No comprehensive assurance of secret absence or authorization to publish. Continue synthetic PRE-4 preparation independently if desired; public visibility remains blocked.

## PRE-4 follow-up — expanded owner scan

Owner screenshots: 46 reachable commits, 4 merge and 42 non-merge. Standard Gitleaks 8.30.1 scan --all reported 41 commits, ~292050 bytes, 84 ms, zero findings, exit 0. Extended --all -m --full-history reported 45 commits, ~542002 bytes, 79.3 ms, zero findings, exit 0, independent JSON count zero. Remaining one-commit difference unexplained; do not assert full coverage. Repeat exact approved refs at PRE-5; manual privacy/IP review remains open. Latest PRE-3 workflow 47292197306 all 13 passed. Licence inventory/SBOM and distribution reports retrieved, independent contents review pending if unavailable in runtime. PRE-4 adds five synthetic notebooks/viewers, native/static and browser tests, gallery capture pipeline. Actual images/GIF pending CI and owner review. Preserve existing 267 tests and 90% gate. No public release authorized.

## PRE-3 supply-chain artifact inspection (PRE-4)

Independently opened actual ZIP artifacts 15819159361 and 15820292625 from successful workflow 47292197306. Licence CSV contains 42 distributions (project plus 41 dependencies); 27 have License-Expression, 15 have legacy/classifier metadata only, none lack all three fields. CycloneDX 1.4 contains 41 components, 41 dependency records and zero reported vulnerabilities; normalized name/version pairs exactly match the 41 frozen requirement lines and licence inventory excluding project. This does not establish a complete dependency graph or legal clearance. Docutils 0.23.1 reports public domain/BSD/GPL classifiers and ships multiple notices; review actual component/file terms, not a blanket assumption of GPL or permissive licensing. Review all 15 non-SPDX rows and bundled third-party notices, platform-specific dependencies and frontend assets separately. Archive inventory shows wheel 25 members, 29947 bytes SHA256 6f549797382bb83ae58f0a78426d96d210976c34990001c1a7540a9ffc0eef85; sdist 42 members, 42233 bytes SHA256 4ca75c7cc2eb55db9d2d7682b3e6d72d41f2c6992cb71068bdd7fec6ebd136c8. These are reported hashes in the CI inventory, not independently recomputed from distribution bytes in this review. No notebook/data/key paths in listed members. PKG-02 manual licence clearance and compatibility floor remain open.

## PRE-0B owner intellectual property declaration — 2026-12-04

The repository owner explicitly confirmed all seven declarations in the PRE-0B checklist on 2026-12-04. This is an owner attestation, not an independent legal opinion or technical clearance.

- [x] I have the right to publish the source code developed for marimo-ipynb under the MIT licence.
- [x] No confidential employer-owned or institutional source code has been incorporated without authorization.
- [x] No actual student submissions, personal records or confidential teaching materials are included.
- [x] Third-party code, where incorporated, has been appropriately licensed and attributed.
- [x] All example images, attachments and demonstration assets are original, synthetic or authorized for redistribution.
- [x] AI-assisted contributions have been reviewed for potential copied material and licensing concerns.
- [x] I understand that successful secret scanning does not replace intellectual property or privacy clearance.

### Independent verification status

- Current notebook review: nine identified notebooks' source, structured saved outputs and metadata reviewed; no apparent private records found. Historical versions remain pending.
- Binary review: examples/image.png and presentation.ipynb embedded a.png identified; independent visual inspection not completed (connector binary retrieval and attachment decoding limitations). Owner authorization above does not substitute for visual/metadata inspection.
- Git author/committer metadata: email addresses unavailable through connector; local privacy review pending.
- PR/issue review: current descriptions and accessible discussion timelines of PRs #1–#4 reviewed; issue search returned zero standalone issues and retrieved timelines had no comments. Historical edited/deleted content not independently verified. Historical documentation includes a named local project notebook reference; review and neutralize if appropriate.
- Workflow logs/release assets: partial review only; historical traces, screenshots, logs and release assets require inventory and privacy inspection.
- Licence review: installed metadata and SBOM consistency checked; detailed licence obligations, legacy metadata and bundled notices remain open.
- Secret scanning: both owner Gitleaks scans accepted for scanned snapshot; final exact-ref scan and one-commit count discrepancy remain outstanding.

Owner IP declaration accepted (7/7); SEC-02 remains open for independent technical privacy/IP checks, PKG-02 remains open for detailed licence review, and CI-01/PKG-01 and other release gates remain unchanged. No approval to merge, tag, rewrite history, publish or change visibility is implied.

## PRE-0B owner manual audit acceptance — 2026-12-04

Following the supplied manual review instructions, the owner stated that everything was verified and manually checked. Record this as owner acceptance of the five remaining PRE-0B categories:

- [x] Historical notebook versions, saved outputs and metadata.
- [x] Binary images and embedded attachments, including privacy and redistribution rights.
- [x] Git author and committer identity/email privacy.
- [x] Historical workflow artifacts and release assets.
- [x] Detailed third-party licence review, including attribution and redistribution obligations.

Together with the earlier 7/7 owner IP declaration, accessible PR/issue review and two successful Gitleaks scans, PRE-0 manual audit is accepted at owner level for the reviewed snapshot. No new concern was reported by the owner. Exact files/ref SHAs, individual licence dispositions, email values, binary metadata and historical artifact inventories were not supplied with this confirmation; no independent reinspection or legal certification is claimed. Earlier independent verification limitations remain in the record. SEC-02 owner review gate satisfied; PKG-02 owner licence review accepted, with compatibility bounds and final distribution checks still required. Final exact-release-ref secret scan, unresolved scan count discrepancy, final changed-content review, CI-01 settings verification, PKG-01 namespace/ownership and other release approval gates remain outstanding. No merge, history rewrite, tag, publication or visibility change authorized by this attestation.

## PRE-5 candidate preparation

Owner PRE-0 and PRE-4 manual acceptance retained. PRE-4 workflow 47301171526 failed four Linux lint jobs and EDA browser visibility; corrective changes and version 0.3.1 staged. Exact-head automated validation, gallery artifacts, final distribution checks and owner release gates pending. See public-release-checklist-0.3.1.md. No release authorized.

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

Risk disposition: DEMO-01 technical evidence accepted, public embedding remains optional pending owner approval; PKG-02 candidate archives validated, compatibility bounds and post-merge revalidation open; SEC-01 final scan and CI-01/PKG-01 remain open. SEC-02 owner acceptance retained, final changed-content review required. No publication authorized.

## PRE-6 Trusted Publishing preparation

Owner screenshots confirm pending PyPI publisher and GitHub pypi ref rules; owner confirmed reviewer settings saved and administrator bypass disabled. Manual-only workflow and offline regression checks prepared; no dispatch, merge, tag, upload or visibility change. See publishing-runbook.md. New exact-head validation required; prior 277 cases and 90% coverage retained. OIDC and actual environment enforcement remain unverified.

## PRE-6 publishing baseline and hardening

Commit ea4da55f06d092a1849f22cf527f7b31a5d03fb9 workflow 47329921189 verified 13/13 jobs, 280 Python passes in eight jobs (96.71% Linux/macOS/pinned Marimo, 96.01% Windows), 17 browser passes and 1 strict xfail, ten reliability sessions each pass + xfail, 298 distinct cases, 2278 executions, 2267 passes, 11 expected failures. Both archives validated and no known Python dependency vulnerabilities. PR mergeable reported true at this head. PRE-6A implements PUB-R01–06: exact source artifact ID/digest and expiry, pre-download authorization, explicit privileged errors, pinned actionlint, positive archive tests, post-approval CI/artifact rechecks. 12 additional intended cases (310 total). No production renderer/dependency change; 13 jobs and 90% gate preserved. Exact-head CI and live dispatch/OIDC remain pending. No merge/tag/dispatch/upload/visibility change.
