"""Internal presentation values; no executable notebook objects."""
from dataclasses import dataclass

Scalar = str | int | float | bool | None


@dataclass(frozen=True)
class HtmlResult:
    html: str


@dataclass(frozen=True)
class TableData:
    columns: tuple[str, ...]
    rows: tuple[tuple[Scalar, ...], ...]
    source: str


@dataclass(frozen=True)
class PlotlyData:
    figure_json: str
    fallback_html: str = ""
