"""Internal ordered MIME dispatch; one successful representation per output."""
from dataclasses import dataclass
from typing import Callable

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


def render_bundle(data, renderers=DEFAULT_RENDERERS):
    """Try registered MIME types in explicit priority order, not JSON order.

    None means the representation was rejected; unexpected renderer errors
    propagate rather than being silently concealed.
    """
    for renderer in renderers:
        for mime in renderer.mime_types:
            if mime in data:
                result = renderer.render(data[mime], mime)
                if result is not None:
                    return result
    return '<p><em>[Unsupported saved output]</em></p>'


def render_output(output):
    kind = output.get('output_type')
    if kind == 'stream':
        return render_stream(output)
    if kind == 'error':
        return render_error(output)
    return render_bundle(output.get('data', {}))

def resolve_output(output, options, *, native=True):
    kind = output.get('output_type')
    if kind in {'stream', 'error'}:
        return HtmlResult(render_output(output))
    data = output.get('data', {})
    renderers = RICH_RENDERERS if options.rich_tables else DEFAULT_RENDERERS
    if native and options.interactive_plotly and MIME in data:
        chart = build_plotly(data[MIME])
        if chart is not None:
            return replace(chart, fallback_html=render_bundle(data, DEFAULT_RENDERERS))
    result = render_bundle(data, renderers)
    return result if isinstance(result, TableData) else HtmlResult(result)
