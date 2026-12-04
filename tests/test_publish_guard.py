"""Offline regression checks for release authorization boundaries."""
from pathlib import Path
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
# The sdist intentionally lacks development scripts; run full tests from checkout.
sys.path.insert(0, str(SCRIPTS))
from publish_guard import validate_inputs, validate_run, validate_files, JOBS, REPO  # noqa: E402
sys.path.pop(0)

SHA = "a" * 40
DIGEST = "b" * 64


def test_valid_inputs():
    validate_inputs(SHA, "0.3.1", "123", DIGEST, DIGEST)


@pytest.mark.parametrize("index,value", [(0, "abc"), (1, "v0.3.1"), (1, "0.3.1rc1"),
                                        (2, "../1"), (3, "bad"), (4, "bad")])
def test_invalid_inputs(index, value):
    args = [SHA, "0.3.1", "123", DIGEST, DIGEST]
    args[index] = value
    with pytest.raises(ValueError):
        validate_inputs(*args)


def evidence():
    run = dict(head_sha=SHA, head_branch="main", event="push",
               path=".github/workflows/ci.yml", status="completed", conclusion="success",
               head_repository={"full_name": REPO})
    jobs = [dict(name=name, status="completed", conclusion="success") for name in JOBS]
    return run, jobs


def test_good_run():
    validate_run(*evidence(), SHA)


@pytest.mark.parametrize("field,value", [("head_sha", "c"*40), ("head_branch", "other"),
    ("event", "pull_request"), ("path", ".github/workflows/other.yml"),
    ("status", "in_progress"), ("conclusion", "failure"),
    ("head_repository", {"full_name": "other/repo"})])
def test_wrong_run(field, value):
    run, jobs = evidence()
    run[field] = value
    with pytest.raises(ValueError):
        validate_run(run, jobs, SHA)


@pytest.mark.parametrize("kind", ["missing", "failed", "skipped", "duplicate"])
def test_bad_jobs(kind):
    run, jobs = evidence()
    if kind == "missing":
        jobs.pop()
    elif kind == "duplicate":
        jobs[-1] = jobs[0]
    else:
        jobs[0]["conclusion"] = kind
    with pytest.raises(ValueError):
        validate_run(run, jobs, SHA)


def test_extra_archive(tmp_path):
    (tmp_path / "extra.txt").write_text("unexpected")
    with pytest.raises(ValueError, match="inventory"):
        validate_files(tmp_path, "0.3.1", DIGEST, DIGEST)


def test_wrong_hash(tmp_path):
    for suffix in ("-py3-none-any.whl", ".tar.gz"):
        (tmp_path / ("marimo_ipynb-0.3.1" + suffix)).write_bytes(b"wrong")
    with pytest.raises(ValueError, match="SHA256"):
        validate_files(tmp_path, "0.3.1", DIGEST, DIGEST)
