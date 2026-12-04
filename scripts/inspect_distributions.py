"""Inventory distribution archives without extraction; fail on unexpected members."""
import argparse
import base64
import csv
from email.parser import BytesParser
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
import zipfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe_name(name):
    p = PurePosixPath(name)
    require(not p.is_absolute() and ".." not in p.parts and "\\" not in name
            and ":" not in name and bool(p.parts), f"Unsafe member: {name}")


def allowed_wheel(name):
    return bool(re.fullmatch(r"marimo_ipynb/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py", name)
                or re.fullmatch(r"marimo_ipynb-[^/]+\.dist-info/(?:METADATA|WHEEL|RECORD|top_level\.txt|licenses/LICENSE)", name))


def allowed_sdist(name):
    return bool(name in {"LICENSE", "README.md", "PKG-INFO", "pyproject.toml", "setup.cfg"}
                or re.fullmatch(r"src/marimo_ipynb/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.py", name)
                or re.fullmatch(r"src/marimo_ipynb\.egg-info/(?:PKG-INFO|SOURCES\.txt|dependency_links\.txt|requires\.txt|top_level\.txt)", name)
                or re.fullmatch(r"tests/test_[A-Za-z0-9_]+\.py", name))


def inspect(path):
    data = path.read_bytes()
    entries = {}
    if path.suffix == ".whl":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for item in archive.infolist():
                safe_name(item.filename)
                if item.is_dir():
                    continue
                require((item.external_attr >> 16) & 0o170000 in (0, 0o100000),
                        f"Non-regular wheel member: {item.filename}")
                require(allowed_wheel(item.filename), f"Unexpected wheel member: {item.filename}")
                require(item.filename not in entries, "Duplicate wheel member")
                entries[item.filename] = archive.read(item)
        record = next(name for name in entries if name.endswith(".dist-info/RECORD"))
        rows = list(csv.reader(io.StringIO(entries[record].decode("utf-8"))))
        require(len(rows) == len(entries) and {row[0] for row in rows} == set(entries),
                "Wheel RECORD membership mismatch")
        for name, digest, size in rows:
            if name == record:
                require(not digest and not size, "Invalid RECORD self-entry")
                continue
            expected = base64.urlsafe_b64encode(hashlib.sha256(entries[name]).digest()).decode().rstrip("=")
            require(digest == "sha256=" + expected and size == str(len(entries[name])),
                    f"Wheel RECORD mismatch: {name}")
        metadata = next(name for name in entries if name.endswith(".dist-info/METADATA"))
        require(any(name.endswith(".dist-info/licenses/LICENSE") for name in entries), "Missing wheel licence")
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
            roots = set()
            for item in archive:
                safe_name(item.name)
                parts = PurePosixPath(item.name).parts
                roots.add(parts[0])
                if item.isdir():
                    continue
                require(item.isfile() and len(parts) > 1, f"Non-regular sdist member: {item.name}")
                name = "/".join(parts[1:])
                require(allowed_sdist(name), f"Unexpected sdist member: {name}")
                require(name not in entries, "Duplicate sdist member")
                handle = archive.extractfile(item)
                require(handle is not None, f"Cannot read {name}")
                with handle:
                    entries[name] = handle.read()
            require(len(roots) == 1, "Multiple sdist roots")
        require({"LICENSE", "README.md", "pyproject.toml", "PKG-INFO"} <= entries.keys(),
                "Missing sdist metadata or licence")
        metadata = "PKG-INFO"
    meta = BytesParser().parsebytes(entries[metadata])
    require(meta["Name"] == "marimo-ipynb" and meta["License-Expression"] == "MIT",
            "Unexpected package name or licence")
    return {"filename": path.name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "version": meta["Version"], "requires_python": meta["Requires-Python"],
            "requires_dist": meta.get_all("Requires-Dist", []),
            "members": sorted(entries)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    wheels = sorted(args.dist.glob("*.whl"))
    sdists = sorted(args.dist.glob("*.tar.gz"))
    require(len(wheels) == len(sdists) == 1, "Expected one wheel and one sdist")
    results = [inspect(path) for path in wheels + sdists]
    require(results[0]["version"] == results[1]["version"], "Version mismatch")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Inspected {len(results)} distributions")


if __name__ == "__main__":
    main()
