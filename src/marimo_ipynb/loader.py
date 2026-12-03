"""Shared local notebook admission boundary."""
from pathlib import Path
import json
import math
import os
import stat
from time import perf_counter
from .diagnostics import current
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


def finite_float(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("non-finite JSON number")
    return result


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
    started = perf_counter()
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
        chunks = bytearray()
        while len(chunks) <= limits.notebook_bytes:
            chunk = stream.read(min(65536, limits.notebook_bytes + 1 - len(chunks)))
            if not chunk:
                break
            chunks.extend(chunk)
        raw = chunks
    if len(raw) > limits.notebook_bytes:
        raise ResourceLimitError("notebook file size exceeded")
    source = raw.decode("utf-8-sig")
    check_depth(source, limits.json_depth)
    data = json.loads(source, object_pairs_hook=unique_object, parse_constant=reject_constant, parse_float=finite_float)
    check_nodes(data, limits.json_nodes)
    # Historical v1 JSON has no nbformat field. Recognize only the narrow
    # v1 cell structure, never assume arbitrary unversioned JSON is a notebook.
    if isinstance(data, dict) and "nbformat" not in data:
        cells = data.get("cells")
        if (not isinstance(cells, list) or "worksheets" in data or
                "nbformat_minor" in data or not all(
                    isinstance(cell, dict) and (
                        (cell.get("cell_type") == "text" and isinstance(cell.get("text"), str)) or
                        (cell.get("cell_type") == "code" and isinstance(cell.get("code"), str))
                    ) for cell in cells)):
            raise ValueError("Expected a supported notebook version")
        data["nbformat"] = 1
    if not isinstance(data, dict) or type(data.get("nbformat")) is not int or data["nbformat"] not in {1, 2, 3, 4}:
        raise ValueError("Expected a supported notebook version")
    # Normalize the already parsed object instead of parsing the JSON twice.
    version = data["nbformat"]
    if version != 4:
        data = nbformat.convert(nbformat.from_dict(data), 4)
        check_nodes(data, limits.json_nodes)
    if not isinstance(data.get("cells"), list):
        raise ValueError("Expected notebook cells")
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
    from nbformat.v4.rwbase import rejoin_lines, strip_transient
    notebook = strip_transient(rejoin_lines(nbformat.from_dict(data)))
    nbformat.validate(notebook)
    c = current()
    if c is not None:
        c.notebook_bytes = len(raw)
        c.load_seconds = perf_counter()-started
    return path, notebook
