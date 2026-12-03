"""Internal ordered MIME dispatch; one successful representation per output."""
from dataclasses import dataclass
from typing import Callable
from time import perf_counter
from .diagnostics import DiagnosticCode as Code, current, record_output

from .models import HtmlResult, TableData, PlotlyData
from dataclasses import replace
from .renderers.plotly import MIME, build_plotly
from .renderers.table import render_table
from .renderers.image import _MIMES, _image_data
from .renderers.text import render_plain, render_stream, render_error


@dataclass(frozen=True)
class MimeRenderer:
    mime_types: tuple[str, ...]
    render: Callable[[object, str], str | TableData | None]


def render_raster(payload, mime):
    uri = _image_data(payload, mime)
    return f'<img src="{uri}" alt="Saved cell output">' if uri else None


DEFAULT_RENDERERS = (
    MimeRenderer(tuple(dict.fromkeys(_MIMES.values())), render_raster),
    MimeRenderer(('text/plain',), render_plain),
)


RICH_RENDERERS = (
    MimeRenderer(('application/vnd.dataresource+json', 'text/html'), render_table),
    *DEFAULT_RENDERERS,
)


def render_bundle(data, renderers=DEFAULT_RENDERERS, *, decision=None):
    """Try registered MIME types in explicit priority order, not JSON order.

    None means the representation was rejected; unexpected renderer errors
    propagate rather than being silently concealed.
    """
    for renderer in renderers:
        for mime in renderer.mime_types:
            if mime in data:
                result = renderer.render(data[mime], mime)
                if result is not None:
                    if decision is not None:
                        decision[0] = mime
                    return result
                if decision is not None:
                    decision[1].append(Code.INVALID_IMAGE if mime.startswith('image/') else Code.INVALID_TABLE if mime in {'text/html','application/vnd.dataresource+json'} else Code.UNSUPPORTED_MIME)
    return '<p><em>[Unsupported saved output]</em></p>'


def render_output(output):
    kind = output.get('output_type')
    if kind == 'stream':
        return render_stream(output)
    if kind == 'error':
        return render_error(output)
    return render_bundle(output.get('data', {}))

def resolve_output(output, options, *, native=True):
    diagnostic = current() is not None
    started = perf_counter() if diagnostic else 0.0
    kind = output.get('output_type')
    if kind in {'stream', 'error'}:
        result = HtmlResult(render_output(output))
        if diagnostic:
            record_output(kind, [], started)
        return result
    data = output.get('data', {})
    renderers = RICH_RENDERERS if options.rich_tables else DEFAULT_RENDERERS
    reasons = []
    decision = [None, reasons] if diagnostic else None
    if diagnostic:
        if MIME in data and (not native or not options.interactive_plotly):
            reasons.append(Code.FEATURE_DISABLED)
        if not options.rich_tables and any(m in data for m in ('application/vnd.dataresource+json','text/html')):
            reasons.append(Code.FEATURE_DISABLED)
    if native and options.interactive_plotly and MIME in data:
        chart = build_plotly(data[MIME])
        if chart is not None:
            result = replace(chart, fallback_html=render_bundle(data, DEFAULT_RENDERERS))
            if diagnostic:
                record_output(MIME, [], started)
            return result
        if diagnostic:
            from importlib.util import find_spec
            # Do not reveal exception messages or arbitrary notebook MIME keys.
            reasons.append(Code.OPTIONAL_DEPENDENCY_MISSING if find_spec('plotly') is None else Code.INVALID_PLOTLY)
    result = render_bundle(data, renderers, decision=decision)
    if diagnostic:
        if decision[0] is None and not reasons:
            reasons.append(Code.UNSUPPORTED_MIME)
        record_output(decision[0], reasons, started)
    return result if isinstance(result, TableData) else HtmlResult(result)
