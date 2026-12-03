"""Admission and presentation limits. These are not process isolation."""
from dataclasses import dataclass, fields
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

    def charge(self, size):
        if size > self.remaining:
            raise ResourceLimitError("aggregate presentation budget exceeded")
        self.remaining -= size


_current = ContextVar("marimo_ipynb_budget", default=None)


@contextmanager
def rendering_budget(limits):
    token = _current.set(Budget(limits.aggregate_bytes, limits))
    try:
        yield
    finally:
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
