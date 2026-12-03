"""Internal ordered MIME dispatch; one successful representation per output."""
from dataclasses import dataclass
from typing import Callable

from .renderers.image import _MIMES, _image_data
from .renderers.text import render_plain, render_stream, render_error


@dataclass(frozen=True)
class MimeRenderer:
    mime_types: tuple[str, ...]
    render: Callable[[object, str], str | None]


def render_raster(payload, mime):
    uri = _image_data(payload, mime)
    return f'<img src="{uri}" alt="Saved cell output">' if uri else None


DEFAULT_RENDERERS = (
    MimeRenderer(tuple(dict.fromkeys(_MIMES.values())), render_raster),
    MimeRenderer(('text/plain',), render_plain),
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
