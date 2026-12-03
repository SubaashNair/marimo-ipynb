# Security policy

The project is a private release in preparation. It renders notebook content; it is not a sandbox and must not be used to establish trust in untrusted notebooks.

The viewer is designed not to execute notebook code or modify notebook files. The image resolver blocks remote images, absolute paths and paths resolving outside the notebook directory, and applies a per-image size limit. Raw HTML and unsupported active MIME outputs are not rendered directly. Restricted TeX is supported for a subset of expressions. These controls have basic regression coverage, not a comprehensive security audit. Links may lead outside the notebook and large or malformed inputs may consume resources.

Report suspected vulnerabilities privately to the repository owner using an available private communication channel; do not include private notebook contents in public reports. Do not publish a security issue with exploitable details before coordinating remediation. A public reporting address and supported-version policy will be established before public release.
