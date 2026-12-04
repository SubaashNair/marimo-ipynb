"""Fail-closed release preflight. No publishing credentials or upload operation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone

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


def validate_artifact(artifact, run_id, sha, artifact_id, digest, now):
    require(str(artifact["id"]) == artifact_id, "Artifact ID mismatch")
    require(artifact["name"] == "candidate-distributions", "Artifact name mismatch")
    require(artifact["expired"] is False, "Artifact expired")
    require(datetime.fromisoformat(artifact["expires_at"].replace("Z", "+00:00")) > now,
            "Artifact expiry reached")
    require(artifact["digest"] == digest and re.fullmatch(r"sha256:[0-9a-f]{64}", digest),
            "Artifact digest mismatch")
    source = artifact["workflow_run"]
    require(str(source["id"]) == run_id and source["head_sha"] == sha
            and source["head_branch"] == "main", "Artifact source mismatch")
    require(source["repository_id"] == source["head_repository_id"], "Artifact fork mismatch")


def validate_source(sha, version, run_id, artifact_id, digest):
    repo = api(f"repos/{REPO}")
    require(not repo["private"], "Repository must already be public")
    require(api(f"repos/{REPO}/commits/main")["sha"] == sha, "Main moved")
    require(api(f"repos/{REPO}/commits/v{version}")["sha"] == sha, "Tag mismatch")
    release = api(f"repos/{REPO}/releases/tags/v{version}")
    require(not release["draft"] and not release["prerelease"], "Stable GitHub release required")
    run = api(f"repos/{REPO}/actions/runs/{run_id}")
    jobs = api(f"repos/{REPO}/actions/runs/{run_id}/attempts/{run['run_attempt']}/jobs?per_page=100")
    require(jobs["total_count"] == len(JOBS), "Unexpected job count")
    validate_run(run, jobs["jobs"], sha)
    artifact = api(f"repos/{REPO}/actions/artifacts/{artifact_id}")
    validate_artifact(artifact, run_id, sha, artifact_id, digest, datetime.now(timezone.utc))
    require(artifact["workflow_run"]["repository_id"] == repo["id"], "Artifact repository mismatch")
    return run["run_attempt"]


def main():
    import tomllib
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["authorize", "verify"])
    args = parser.parse_args()
    sha, version, run_id, wheel_hash, sdist_hash = [
        os.environ[k] for k in ("RELEASE_SHA", "VERSION", "CI_RUN", "WHEEL_SHA", "SDIST_SHA")
    ]
    validate_inputs(sha, version, run_id, wheel_hash, sdist_hash)
    require(os.environ["GITHUB_REPOSITORY"] == REPO, "Wrong repository")
    require(os.environ["GITHUB_REF"] == "refs/heads/main", "Dispatch from main only")
    require(os.environ["GITHUB_SHA"] == sha, "Dispatch commit mismatch")
    artifact_id = os.environ["ARTIFACT_ID"]
    digest = os.environ["ARTIFACT_DIGEST"]
    require(re.fullmatch(r"[1-9]\d*", artifact_id), "Invalid artifact ID")
    require(re.fullmatch(r"sha256:[0-9a-f]{64}", digest), "Invalid artifact digest")
    attempt = validate_source(sha, version, run_id, artifact_id, digest)
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
    require(project["name"] == "marimo-ipynb" and project["version"] == version, "Source metadata mismatch")
    if args.phase == "authorize":
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"attempt={attempt}", file=output)
    else:
        require(str(attempt) == os.environ["CI_ATTEMPT"], "CI attempt changed")
        validate_files(Path("dist"), version, wheel_hash, sdist_hash)
    print("Release preflight passed")


if __name__ == "__main__":
    main()
