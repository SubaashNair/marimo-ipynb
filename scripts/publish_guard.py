"""Fail-closed release preflight. No publishing credentials or upload operation."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from inspect_distributions import inspect

REPO = "SubaashNair/marimo-ipynb"
JOBS = {
    "python (3.10)", "python (3.11)", "python (3.12)", "python (3.13)",
    "windows (3.10)", "windows (3.13)", "macos-uv", "marimo-compatibility",
    "browser", "browser-reliability", "package", "dependency-audit",
    "performance-comparison",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate_inputs(sha, version, run_id, wheel_hash, sdist_hash):
    require(re.fullmatch(r"[0-9a-f]{40}", sha), "Full release SHA required")
    require(re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version), "Stable version required")
    require(re.fullmatch(r"[1-9]\d*", run_id), "Invalid run ID")
    for digest in (wheel_hash, sdist_hash):
        require(re.fullmatch(r"[0-9a-f]{64}", digest), "Invalid SHA256")


def validate_run(run, jobs, sha):
    require(run["head_sha"] == sha and run["head_branch"] == "main", "CI SHA/ref mismatch")
    require(run["event"] == "push" and run["path"] == ".github/workflows/ci.yml",
            "Require main push quality workflow")
    require(run["status"] == "completed" and run["conclusion"] == "success", "CI not successful")
    require(run["head_repository"]["full_name"] == REPO, "Wrong source repository")
    require(len(jobs) == len(JOBS) and {j["name"] for j in jobs} == JOBS,
            "Required job inventory mismatch")
    require(all(j["status"] == "completed" and j["conclusion"] == "success" for j in jobs),
            "Required job unsuccessful")


def validate_files(directory, version, wheel_hash, sdist_hash):
    expected = {
        f"marimo_ipynb-{version}-py3-none-any.whl": wheel_hash,
        f"marimo_ipynb-{version}.tar.gz": sdist_hash,
    }
    paths = list(directory.iterdir())
    require({p.name for p in paths} == set(expected), "Unexpected archive inventory")
    for p in paths:
        require(p.is_file() and not p.is_symlink(), "Not a regular archive")
        require(hashlib.sha256(p.read_bytes()).hexdigest() == expected[p.name], "SHA256 mismatch")
        require(inspect(p)["version"] == version, "Archive metadata version mismatch")


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", path], text=True))


def main():
    import tomllib
    sha, version, run_id, wheel_hash, sdist_hash = [
        os.environ[k] for k in ("RELEASE_SHA", "VERSION", "CI_RUN", "WHEEL_SHA", "SDIST_SHA")
    ]
    validate_inputs(sha, version, run_id, wheel_hash, sdist_hash)
    require(os.environ["GITHUB_REPOSITORY"] == REPO, "Wrong repository")
    require(os.environ["GITHUB_REF"] == "refs/heads/main", "Dispatch from main only")
    require(os.environ["GITHUB_SHA"] == sha, "Dispatch commit mismatch")
    require(not api(f"repos/{REPO}")["private"], "Repository must already be public")
    require(api(f"repos/{REPO}/commits/main")["sha"] == sha, "Main moved")
    require(api(f"repos/{REPO}/commits/v{version}")["sha"] == sha, "Tag mismatch")
    release = api(f"repos/{REPO}/releases/tags/v{version}")
    require(not release["draft"] and not release["prerelease"], "Stable GitHub release required")
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
    require(project["name"] == "marimo-ipynb" and project["version"] == version, "Source metadata mismatch")
    run = api(f"repos/{REPO}/actions/runs/{run_id}")
    jobs = api(f"repos/{REPO}/actions/runs/{run_id}/attempts/{run['run_attempt']}/jobs?per_page=100")
    require(jobs["total_count"] == len(JOBS), "Unexpected job count")
    validate_run(run, jobs["jobs"], sha)
    validate_files(Path("dist"), version, wheel_hash, sdist_hash)
    print("Release preflight passed")


if __name__ == "__main__":
    main()
