"""Collect installed distribution licence metadata, not legal clearance."""
import argparse
import csv
from importlib.metadata import distributions
from pathlib import Path
import re


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = []
    for dist in distributions():
        meta = dist.metadata
        name = meta["Name"]
        if re.sub(r"[-_.]+", "-", name).lower() in {"pip", "setuptools", "wheel"}:
            continue
        expression = meta.get("License-Expression") or ""
        classifiers = "; ".join(c for c in meta.get_all("Classifier", []) if c.startswith("License ::"))
        legacy = meta.get("License") or ""
        files = "; ".join(str(p) for p in (dist.files or []) if any(
            part.lower().startswith(("license", "licence", "copying", "notice"))
            for part in p.parts
        ))
        rows.append({"name": name, "version": dist.version, "license_expression": expression,
                     "license_classifiers": classifiers, "legacy_license": legacy,
                     "license_files": files,
                     "review": "metadata available; review terms and notices" if expression or classifiers or legacy
                     else "missing metadata; manual review required"})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["name", "version", "license_expression",
                              "license_classifiers", "legacy_license", "license_files", "review"])
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda row: row["name"].lower()))
    print(f"Recorded {len(rows)} installed distributions in {args.output}")


if __name__ == "__main__":
    main()
