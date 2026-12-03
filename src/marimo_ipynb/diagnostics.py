"""Opt-in, content-free diagnostic records."""
from contextvars import ContextVar
from dataclasses import dataclass, asdict
from enum import Enum
from time import perf_counter
from typing import Any


class DiagnosticCode(str, Enum):
    RENDERED = "rendered"
    HIDDEN_BY_OPTION = "hidden_by_option"
    UNSUPPORTED_MIME = "unsupported_mime"
    FEATURE_DISABLED = "feature_disabled"
    INVALID_IMAGE = "invalid_image"
    INVALID_TABLE = "invalid_table"
    INVALID_PLOTLY = "invalid_plotly"
    OPTIONAL_DEPENDENCY_MISSING = "optional_dependency_missing"
    FALLBACK_SELECTED = "fallback_selected"


@dataclass(frozen=True)
class OutputDiagnostic:
    cell: int
    output: int
    selected_mime: str | None
    status: str
    reasons: tuple[DiagnosticCode, ...]
    seconds: float


@dataclass(frozen=True)
class CellDiagnostic:
    cell: int
    kind: str
    status: str
    seconds: float
    presentation_bytes: int


@dataclass(frozen=True)
class ResourceUsage:
    notebook_bytes: int
    presentation_bytes: int
    presentation_limit: int


@dataclass(frozen=True)
class CacheStats:
    hits: int
    misses: int
    evictions: int
    retained_bytes: int
    entries: int


@dataclass(frozen=True)
class RenderDiagnostics:
    seconds: float
    load_seconds: float
    cells: tuple[CellDiagnostic, ...]
    outputs: tuple[OutputDiagnostic, ...]
    resources: ResourceUsage
    cache: CacheStats

    def to_records(self):
        return [dict(asdict(record), reasons=[code.value for code in record.reasons]) for record in self.outputs]


@dataclass(frozen=True)
class RenderResult:
    content: Any
    diagnostics: RenderDiagnostics


class Collector:
    def __init__(self):
        self.started = perf_counter()
        self.load_seconds = 0.0
        self.notebook_bytes = 0
        self.cells = []
        self.outputs = []
        self.cell = 0
        self.output = 0
        self.resources = ResourceUsage(0, 0, 0)
        self.cache = CacheStats(0, 0, 0, 0, 0)

    def finish(self):
        return RenderDiagnostics(perf_counter()-self.started, self.load_seconds,
                                 tuple(self.cells), tuple(self.outputs), self.resources, self.cache)


_current = ContextVar("mip_diagnostics", default=None)


def current():
    return _current.get()


def collect(call, *args, **kwargs):
    collector = Collector()
    token = _current.set(collector)
    try:
        content = call(*args, **kwargs)
        return RenderResult(content, collector.finish())
    finally:
        _current.reset(token)


def record_output(mime, reasons, started):
    c = current()
    if c is None:
        return
    c.output += 1
    status = "rejected" if mime is None else ("fallback" if reasons else "rendered")
    codes = tuple(dict.fromkeys(reasons + ([DiagnosticCode.FALLBACK_SELECTED] if status == "fallback" else [])))
    c.outputs.append(OutputDiagnostic(c.cell, c.output, mime, status,
                                      codes or (DiagnosticCode.RENDERED,), perf_counter()-started))


def record_hidden_outputs(count):
    c = current()
    if c is not None:
        for _ in range(count):
            c.output += 1
            c.outputs.append(OutputDiagnostic(c.cell,c.output,None,"hidden",(DiagnosticCode.HIDDEN_BY_OPTION,),0.0))
