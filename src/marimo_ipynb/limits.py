"""Admission and presentation limits. These are not process isolation."""
from dataclasses import dataclass, fields, field
from .cache import RasterCache
from .diagnostics import current, ResourceUsage, CellDiagnostic, record_hidden_outputs
from time import perf_counter
from contextvars import ContextVar
from contextlib import contextmanager


class ResourceLimitError(ValueError):
    """Notebook exceeds a configured resource limit."""


@dataclass(frozen=True)
class ResourceLimits:
    notebook_bytes: int = 100 * 1024 * 1024
    max_cells: int = 5000
    outputs_per_cell: int = 100
    json_depth: int = 32
    json_nodes: int = 2000000
    aggregate_bytes: int = 50 * 1024 * 1024
    image_max_dimension: int = 8192
    image_max_pixels: int = 25000000
    image_max_frames: int = 100
    image_max_total_pixels: int = 50000000

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if type(value) is not int or value <= 0:
                raise ValueError(field.name + " must be a positive integer")
        if self.json_depth > 128:
            raise ValueError("json_depth must not exceed 128")


@dataclass
class Budget:
    remaining: int
    limits: ResourceLimits
    cache: RasterCache = field(default_factory=RasterCache)

    def charge(self, size):
        if size > self.remaining:
            raise ResourceLimitError("aggregate presentation budget exceeded")
        self.remaining -= size


_current = ContextVar("marimo_ipynb_budget", default=None)


@contextmanager
def rendering_budget(limits, *, cache_enabled=True):
    budget = Budget(limits.aggregate_bytes, limits, RasterCache(max_entries=128 if cache_enabled else 0))
    token = _current.set(budget)
    try:
        yield
    finally:
        c = current()
        if c is not None:
            c.resources = ResourceUsage(c.notebook_bytes, limits.aggregate_bytes-budget.remaining, limits.aggregate_bytes)
            c.cache = budget.cache.stats()
        _current.reset(token)


def charge(size):
    budget = _current.get()
    if budget is not None:
        budget.charge(size)


def ensure_capacity(size):
    """Check remaining capacity without charging it twice."""
    budget = _current.get()
    if budget is not None and size > budget.remaining:
        raise ResourceLimitError("aggregate presentation budget exceeded")


def current_limits():
    budget = _current.get()
    return budget.limits if budget is not None else ResourceLimits()

def current_cache():
    budget = _current.get()
    return budget.cache if budget is not None and budget.cache.max_entries else None


def tracked_cells(cells, show_code, show_outputs):
    c = current()
    if c is None:
        yield from cells
        return
    budget = _current.get()
    for number, cell in enumerate(cells, 1):
        c.cell, c.output = number, 0
        started = perf_counter()
        before = budget.remaining
        visible = cell.cell_type != "code" or show_code or (show_outputs and bool(cell.get("outputs")))
        if not show_outputs:
            record_hidden_outputs(len(cell.get("outputs", [])))
        yield cell
        c.cells.append(CellDiagnostic(number,cell.cell_type,"rendered" if visible else "hidden",
                                      perf_counter()-started,before-budget.remaining))
