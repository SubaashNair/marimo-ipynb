# Contributing to marimo-ipynb

Thank you for helping improve read-only notebook previews in marimo. Bug reports, synthetic reproductions, documentation, compatibility testing and targeted fixes are welcome. While the repository is private, contributions are limited to authorized collaborators; these guidelines prepare for public participation.

Read the [code of conduct](CODE_OF_CONDUCT.md), [support guide](SUPPORT.md), [security policy](SECURITY.md) and [maintenance policy](docs/maintenance.md) first. Report vulnerabilities privately rather than through ordinary issues.

## Before starting

Search existing issues and pull requests. For significant changes to public APIs, rendering trust boundaries, dependency requirements or architecture, discuss the proposal before implementing it. Keep the read-only contract: do not execute notebook cells, modify source notebooks or introduce arbitrary active MIME rendering.

## Development setup

Use Python 3.10–3.13 in an isolated environment. Obtain an authorized checkout (or a fork once public), create a focused branch and follow [development instructions](docs/development.md). Use uv or pip as appropriate.

## Tests and review

- Add focused tests for behavior changes and regressions; preserve existing tests and the 90% combined statement/branch coverage gate.
- Run compilation, Ruff, coverage-enabled pytest, and relevant Chromium browser checks. Check wheel/sdist builds for packaging changes.
- Do not weaken assertions, silently retry interactions, or remove strict expected failures to make CI green. Explain any justified skips or test changes.
- Use minimal synthetic notebooks and datasets. Never commit student work, proprietary materials, credentials, local absolute paths or unredacted logs. Inspect notebook outputs, metadata, screenshots and archives before sharing.
- Document user-facing changes in the API/user guide and changelog when appropriate. Keep pull requests focused; explain the motivation, tests, compatibility/security implications and any limitations.
- By contributing code or documentation, you agree to license your contribution under the project's [MIT licence](LICENSE); contribute only material you have the right to share. Identify applicable third-party attribution and licences.

Open a draft pull request for review. Maintainers may request revisions or decline changes outside scope. Only the repository owner can authorize release tags, publication and visibility changes; a passing CI run is not publication approval.
