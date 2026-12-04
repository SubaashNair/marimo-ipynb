# Security policy

marimo-ipynb renders saved notebook content. It is not a sandbox or a way to establish trust in hostile notebooks. Only preview trusted files and directories; do not deploy it as an untrusted multi-tenant file service. See the [threat model](docs/security.md) for precise boundaries.

## Supported versions

During private v0.3 development, security fixes are targeted at the latest maintained v0.3 release line. Older development builds and release candidates are not supported for fixes. No guaranteed patch or response timeline is offered. The [maintenance policy](docs/maintenance.md) describes the proposed ongoing support model; public support begins only after launch approval.

## Report a vulnerability privately

For authorized collaborators, use an existing private channel to contact the repository owner. After GitHub private vulnerability reporting has been enabled and verified, use the repository Security tab's private reporting option (when available). Do not use public issues, pull requests or discussions for exploitable details. The reporting setting has not yet been verified; confirming a working private reporting route is a mandatory public-release gate.

Provide a concise description, affected package/Marimo/Python versions, platform, impact, and a minimal synthetic reproduction. Include only the necessary sanitized logs. Never send real credentials, confidential notebooks or student data. If a secret has been exposed, revoke or rotate it promptly.

The maintainer will review reports on a best-effort basis, assess scope, coordinate remediation and discuss disclosure timing. Please allow reasonable time for investigation before public disclosure. Do not access other users' data or systems when testing. No bug bounty, SLA or legal safe-harbor promise is implied.

## Scope

Potential notebook code execution, filesystem boundary bypass, active content injection, unexpected disclosure and resource-limit bypass are relevant. Known restrictions and upstream issues (including the documented MathJax legend reset) should be reported through normal support channels unless there is a distinct security impact. Report vulnerabilities in dependencies to their maintainers as appropriate.

The project uses bounded admission, restricted MIME rendering, local image checks and a resolved Python dependency audit. These are not comprehensive penetration testing, frontend/OS audits or proof of security. Follow the [support guide](SUPPORT.md) for ordinary bugs.
