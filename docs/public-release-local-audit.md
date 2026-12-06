# PRE-0 local audit procedure

Run on your Mac in a separate private audit directory, not the existing working tree. Authenticate GitHub using your existing credential helper; never paste tokens into commands or reports. Do not publish the output.

```bash
umask 077
audit_dir="$(mktemp -d)"
git clone --mirror https://github.com/SubaashNair/marimo-ipynb.git "$audit_dir/repo.git"
git -C "$audit_dir/repo.git" for-each-ref --format='%(refname) %(objectname)' > "$audit_dir/refs.txt"
git -C "$audit_dir/repo.git" log --all --format='%H %ae %ce' > "$audit_dir/authors.txt"
git -C "$audit_dir/repo.git" log --all --name-only --format= | sort -u > "$audit_dir/history-paths.txt"
git -C "$audit_dir/repo.git" rev-list --objects --all > "$audit_dir/objects.txt"
# Install a trusted gitleaks release separately (e.g. brew install gitleaks).
gitleaks version
gitleaks git --redact=100 --log-opts="--all" --report-format json --report-path "$audit_dir/gitleaks.json" "$audit_dir/repo.git"

```
Gitleaks exit 1 normally means findings; other errors must be investigated, not treated as a clean result. Review the report locally. A mirror clone covers fetched refs, not every deleted/unreachable object, cached PR diff, historical workflow log or release asset. Review GitHub PRs/issues, Actions artifacts/logs, release assets, tags, branch settings, author addresses, and permissions separately. Do not share raw findings or email addresses. Rotate/revoke real secrets before any history cleanup; coordinate any rewrite explicitly, including benchmark baseline SHA references.

Check all historical paths for .env files, keys, notebooks, datasets, archives, student names and private paths. Inspect notebook outputs/metadata and binary archives, not just filenames. Audit current clean checkout separately with gitleaks dir --redact=100 and inspect built wheel/sdist member lists. Verify licenses and notices for dependencies and fixtures, generate SBOM on a clean resolved environment. Check PyPI project name and ownership via official PyPI UI, configure Trusted Publishing only after owner authorization; never upload to test availability. Review GitHub security settings and enable private vulnerability reporting when appropriate.

Return only sanitized counts: refs/commits scanned, scanner version, findings by disposition, scan errors, privacy/IP review pass/fail, archive review, settings verification and unresolved blockers. Keep reports outside the repository. Do not delete branches or rewrite history as part of this audit.
