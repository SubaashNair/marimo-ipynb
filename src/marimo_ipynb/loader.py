"""Shared local notebook admission boundary."""
from pathlib import Path
import json
import os
import stat
import nbformat
from .limits import ResourceLimits, ResourceLimitError


def check_depth(source, maximum):
    depth = 0
    quoted = escaped = False
    for char in source:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            if depth > maximum:
                raise ResourceLimitError("JSON nesting depth exceeded")
        elif char in "]}":
            depth -= 1


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("non-finite JSON constant")


def check_nodes(value, limit):
    stack = [iter((value,))]
    count = 0
    while stack:
        item = next(stack[-1], _END)
        if item is _END:
            stack.pop()
            continue
        count += 1
        if count > limit:
            raise ResourceLimitError("JSON node count exceeded")
        if isinstance(item, dict):
            stack.append(iter(item.values()))
        elif isinstance(item, list):
            stack.append(iter(item))


_END = object()


def load_notebook(path, limits=None):
    limits = limits or ResourceLimits()
    path = Path(path).resolve(strict=True)
    if path.suffix.lower() != '.ipynb':
        raise ValueError('Expected an .ipynb file')
    if not path.is_file():
        raise ValueError("Expected a regular notebook file")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Expected a regular notebook file")
        if info.st_size > limits.notebook_bytes:
            raise ResourceLimitError("notebook file size exceeded")
        raw = stream.read(limits.notebook_bytes + 1)
    if len(raw) > limits.notebook_bytes:
        raise ResourceLimitError("notebook file size exceeded")
    source = raw.decode("utf-8-sig")
    check_depth(source, limits.json_depth)
    data = json.loads(source, object_pairs_hook=unique_object, parse_constant=reject_constant)
    check_nodes(data, limits.json_nodes)
    if not isinstance(data, dict) or data.get("nbformat") != 4 or not isinstance(data.get("cells"), list):
        raise ValueError("Expected a version 4 notebook with cells")
    if len(data["cells"]) > limits.max_cells:
        raise ResourceLimitError("notebook cell count exceeded")
    for cell in data["cells"]:
        if not isinstance(cell, dict):
            raise ValueError("invalid notebook cell")
        outputs = cell.get("outputs", [])
        if not isinstance(outputs, list):
            raise ValueError("invalid cell outputs")
        if len(outputs) > limits.outputs_per_cell:
            raise ResourceLimitError("outputs per cell exceeded")
        if any(not isinstance(out, dict) or not isinstance(out.get("data", {}), dict) for out in outputs):
            raise ValueError("invalid saved output")
    notebook = nbformat.reads(source, as_version=4)
    nbformat.validate(notebook)
    return path, notebook
