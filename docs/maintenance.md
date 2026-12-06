# Maintenance and release policy

This policy defines the intended project maintenance model. The repository owner approves adoption and all public release decisions; private preparation is not public availability.

## Scope and compatibility

Maintain the read-only notebook preview contract and documented public API. Internal helpers are not compatibility promises. Python >=3.10 is declared; see the [tested matrix](compatibility.md) for actual platform/version coverage. The dependency lower bounds and Marimo compatibility floor remain subject to evidence-based PRE-3 review. Do not promise compatibility with all versions or browsers.

The latest maintained v0.3 release line is the security-fix target during current preparation. Older development releases and candidates are not maintained. Review supported versions when a new stable line is released; no fixed maintenance period or SLA is promised.

## Versioning

Use PEP 440-compatible versions and semantic-versioning conventions appropriate for a pre-1.0 package: patch releases for compatible fixes and maintenance; minor releases for new features and potentially incompatible changes. Prefer backward compatibility, document any breaking change, and offer migration guidance where feasible. Do not silently change an established public interface. Pre-release identifiers distinguish development and release-candidate builds.

## Quality and approval

For each release, validate the exact commit, preserve the existing test suite and 90% coverage gate, run the cross-platform matrix, browser and reliability checks, package installation checks, dependency audit and performance comparison. Track known expected failures explicitly. Review security boundaries, synthetic examples and documentation. Verify archive contents, provenance, licence obligations and outstanding release blockers. A passing test does not establish security or zero intermittent failures.

The current MathJax/Plotly race is an upstream limitation, not a production fix; retain the strict expected-failure test until evidence supports changing it.

Prefer focused reviewed PRs and a merge strategy preserving benchmark-baseline ancestry. Only the owner authorizes merge of release preparation, tags, GitHub releases, PyPI uploads and public visibility; these are separate decisions. Do not add automatic publication without explicit authorization. Review [release audit](public-release-audit.md) and [security policy](../SECURITY.md) before launch.

## Triage

Prioritize security, data integrity and compatibility regressions, then correctness and usability, followed by features. Route independent upstream failures upstream, retaining a local regression when useful. Close duplicate/out-of-scope requests with an explanation when practical. Contributions remain subject to review and maintainer capacity.
