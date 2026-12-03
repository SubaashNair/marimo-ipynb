# Threat model (dev3)

The input is a potentially malformed local notebook, including saved MIME bundles, metadata, attachments and relative image references. The caller chooses the notebook and is responsible for the surrounding directory and process environment. The library does not execute notebook code, launch kernels, fetch remote images or intentionally embed notebook-provided JavaScript. It is not a sandbox.

Admission: regular files, bounded read, UTF-8 JSON, duplicate-key and non-finite constant rejection, lexical nesting limit, iterative node count and cell/output limits. Version 4 only; notebook schema checked by nbformat. Legacy pre-v4 input is deliberately rejected rather than converted. Node limits apply after JSON parsing; file size is the preparse allocation bound.

Presentation: a context-local cumulative byte budget charges generated HTML, native Markdown, table serialization and chart JSON plus fallback. Exceeding it aborts the call with ResourceLimitError, not a partial document. This is a presentation-size bound, not an exact memory cap. Individual raster, table and Plotly limits remain. Temporary allocations, decompression, browser rendering and runtime overhead are not fully bounded. Raster signatures are not full image validation.

Filesystem: local images resolve under the notebook directory, traversal is rejected, regular-file checks and bounded descriptor reads with no-follow path components on supported POSIX platforms. Caller-selected notebook symlinks resolve to their target; same-directory image symlinks are allowed if their target stays inside root. Platforms without descriptor support retain the older path-based checks and are not race-proof. Do not expose this viewer as a multi-tenant file service.

HTML: no raw saved output HTML except restricted text-only table extraction; Markdown sanitizer allows only raster data image sources and ordinary links. Links are user navigation, not automatically fetched by this library. External browser requests are tested in controlled fixtures, not guaranteed absent for all Marimo configurations/extensions. Plotly only accepts restricted traces and properties; templates are discarded. Dependencies and browser implementations remain trusted.

Audit: CI scans the resolved Python runtime plus optional Plotly dependencies using pip-audit. Findings or service failures fail the audit job; no automatic ignores. It does not audit frontend bundles or OS libraries. Review results before acceptance. Do not claim vulnerability-free status.

Unsupported threats: hostile concurrent filesystem modification beyond documented protections, resource exhaustion beyond admission/presentation bounds, malicious installed dependencies, browser vulnerabilities, arbitrary untrusted Python execution by the host, and confidential data accidentally included in the notebook itself.
