"""Offline regression checks for release authorization boundaries."""
import base64
import csv
from datetime import datetime, timezone
import hashlib
import io
from pathlib import Path
import tarfile
import zipfile
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
# The sdist intentionally lacks development scripts; run full tests from checkout.
sys.path.insert(0, str(SCRIPTS))
from publish_guard import validate_inputs, validate_run, validate_files, validate_artifact, JOBS, REPO  # noqa: E402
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


def artifact():
    return dict(id=456, name="candidate-distributions", expired=False,
                expires_at="2099-01-01T00:00:00Z", digest="sha256:" + DIGEST,
                workflow_run=dict(id=123, head_sha=SHA, head_branch="main",
                                  repository_id=42, head_repository_id=42))


def test_artifact_valid():
    validate_artifact(artifact(), "123", SHA, "456", "sha256:" + DIGEST,
                      datetime(2026, 1, 1, tzinfo=timezone.utc))


@pytest.mark.parametrize("field,value", [
    ("id", 789), ("name", "other"), ("expired", True),
    ("expires_at", "2000-01-01T00:00:00Z"), ("digest", "sha256:" + "c"*64),
    ("workflow_run", dict(id=124, head_sha=SHA, head_branch="main",
                          repository_id=42, head_repository_id=42)),
    ("workflow_run", dict(id=123, head_sha="c"*40, head_branch="main",
                          repository_id=42, head_repository_id=42)),
    ("workflow_run", dict(id=123, head_sha=SHA, head_branch="other",
                          repository_id=42, head_repository_id=42)),
    ("workflow_run", dict(id=123, head_sha=SHA, head_branch="main",
                          repository_id=42, head_repository_id=43)),
])
def test_artifact_rejected(field, value):
    data = artifact()
    data[field] = value
    with pytest.raises(ValueError):
        validate_artifact(data, "123", SHA, "456", "sha256:" + DIGEST,
                          datetime(2026, 1, 1, tzinfo=timezone.utc))


def make_archives(directory, version="0.3.1"):
    metadata = f"Name: marimo-ipynb\nVersion: {version}\nLicense-Expression: MIT\nRequires-Python: >=3.10\n\n".encode()
    prefix = "marimo_ipynb-0.3.1.dist-info/"
    members = {prefix + "METADATA": metadata, prefix + "licenses/LICENSE": b"MIT"}
    record = io.StringIO()
    writer = csv.writer(record, lineterminator="\n")
    for name, data in members.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip("=")
        writer.writerow((name, "sha256=" + digest, len(data)))
    writer.writerow((prefix + "RECORD", "", ""))
    members[prefix + "RECORD"] = record.getvalue().encode()
    wheel = directory / "marimo_ipynb-0.3.1-py3-none-any.whl"
    with zipfile.ZipFile(wheel, "w") as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    sdist = directory / "marimo_ipynb-0.3.1.tar.gz"
    with tarfile.open(sdist, "w:gz") as archive:
        for name, data in {"PKG-INFO": metadata, "LICENSE": b"MIT",
                           "README.md": b"demo", "pyproject.toml": b"demo"}.items():
            member = tarfile.TarInfo("marimo_ipynb-0.3.1/" + name)
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))
    return tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in (wheel, sdist))


def test_valid_archives(tmp_path):
    validate_files(tmp_path, "0.3.1", *make_archives(tmp_path))


def test_wrong_archive_metadata(tmp_path):
    with pytest.raises(ValueError, match="metadata version"):
        validate_files(tmp_path, "0.3.1", *make_archives(tmp_path, "0.3.2"))
