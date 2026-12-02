"""Read-only notebook rendering; never executes notebook code."""
import base64
import binascii
import html
from pathlib import Path
from urllib.parse import unquote, urlsplit

import bleach
import nbformat
from markdown_it import MarkdownIt

_MAX_IMAGE = 10 * 1024 * 1024
_MIMES = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp'}
_TAGS = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'strong', 'em', 's', 'blockquote', 'pre', 'code', 'hr', 'br', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'a', 'img']


def _image_data(data, mime):
    if mime not in _MIMES.values():
        return None
    try:
        if isinstance(data, str):
            if len(data) > 2 * _MAX_IMAGE:
                return None
            data = base64.b64decode(data, validate=True)
        if len(data) > _MAX_IMAGE:
            return None
    except (ValueError, TypeError, binascii.Error):
        return None
    signatures = {'image/png': b'\x89PNG\r\n\x1a\n', 'image/jpeg': b'\xff\xd8\xff', 'image/gif': b'GIF8', 'image/webp': b'RIFF'}
    if not data.startswith(signatures[mime]) or (mime == 'image/webp' and data[8:12] != b'WEBP'):
        return None
    return f'data:{mime};base64,' + base64.b64encode(data).decode('ascii')


def _resolve(src, root, attachments):
    if src.startswith('attachment:'):
        bundle = attachments.get(unquote(src[len('attachment:'):]), {})
        for mime in _MIMES.values():
            if mime in bundle:
                result = _image_data(bundle[mime], mime)
                if result:
                    return result
        return None
    try:
        url = urlsplit(src)
        if url.scheme or url.netloc or url.query or url.fragment:
            return None
        relative = Path(unquote(url.path))
        if relative.is_absolute():
            return None
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file() or path.stat().st_size > _MAX_IMAGE:
            return None
        mime = _MIMES.get(path.suffix.lower())
        return _image_data(path.read_bytes(), mime) if mime else None
    except (OSError, ValueError, RuntimeError):
        return None


def _markdown(source, root, attachments):
    md = MarkdownIt('commonmark', {'html': False}).enable('table')
    def image(tokens, idx, options, env):
        token = tokens[idx]
        alt = html.escape(token.content, quote=True)
        data = _resolve(token.attrGet('src') or '', root, attachments)
        return f'<img src="{data}" alt="{alt}">' if data else f'<em>[Image unavailable: {alt}]</em>'
    md.renderer.rules['image'] = image
    return bleach.clean(md.render(source), tags=_TAGS, attributes={'a': ['href', 'title'], 'img': ['src', 'alt'], 'code': ['class'], 'ol': ['start']}, protocols=['http', 'https', 'mailto', 'data'], strip=True)


def _pre(text):
    return '<pre><code>' + html.escape(text) + '</code></pre>'


def _output(output):
    kind = output.get('output_type')
    if kind == 'stream':
        return _pre(output.get('text', ''))
    if kind == 'error':
        return _pre('\n'.join(output.get('traceback', [])) or str(output.get('evalue', '')))
    data = output.get('data', {})
    for mime in _MIMES.values():
        if mime in data:
            uri = _image_data(data[mime], mime)
            if uri:
                return f'<img src="{uri}" alt="Saved cell output">'
    if 'text/plain' in data:
        return _pre(data['text/plain'])
    return '<p><em>[Unsupported saved output]</em></p>'


def render_html(path, *, show_code=True, show_outputs=True):
    """Produce static HTML from a local notebook, without importing marimo."""
    path = Path(path).resolve(strict=True)
    if path.suffix.lower() != '.ipynb':
        raise ValueError('Expected an .ipynb file')
    notebook = nbformat.read(path, as_version=4)
    parts = []
    for cell in notebook.cells:
        if cell.cell_type == 'markdown':
            parts.append(_markdown(cell.source, path.parent, cell.get('attachments', {})))
        elif cell.cell_type == 'code':
            if show_code:
                parts.append(_pre(cell.source))
            if show_outputs:
                parts.extend(_output(out) for out in cell.get('outputs', []))
        elif cell.cell_type == 'raw':
            parts.append(_pre(cell.source))
    return '<div class="marimo-ipynb">' + '\n'.join(parts) + '</div>'


def _code_fence(source, language=""):
    """Choose a fence longer than any backtick run in the source."""
    import re

    longest = max((len(run) for run in re.findall(r"\x60+", source)), default=0)
    fence = "\x60" * max(3, longest + 1)
    return f"{fence}{language}\n{source}\n{fence}"


def _native_markdown(source, root, attachments):
    """Use sanitized HTML inside the native Markdown styling context.

    Raw notebook HTML is escaped by markdown-it before sanitization.
    Only the image resolver can introduce actual image elements.
    """
    return _markdown(source, root, attachments)


def read_ipynb(path, *, show_code=True, show_outputs=True):
    """Display a local notebook with native marimo layout and typography."""
    import marimo as mo

    path = Path(path).resolve(strict=True)
    if path.suffix.lower() != '.ipynb':
        raise ValueError('Expected an .ipynb file')
    notebook = nbformat.read(path, as_version=4)
    parts = []
    language = notebook.metadata.get('language_info', {}).get('name', 'python')
    # Do not interpolate arbitrary notebook metadata into a Markdown fence.
    if language not in {'python', 'r', 'julia', 'sql', 'bash', 'javascript'}:
        language = 'text'
    for cell in notebook.cells:
        if cell.cell_type == 'markdown':
            parts.append(mo.md(_native_markdown(cell.source, path.parent, cell.get('attachments', {}))))
        elif cell.cell_type == 'code':
            if show_code:
                parts.append(mo.md(_code_fence(cell.source, language)))
            if show_outputs:
                for output in cell.get('outputs', []):
                    parts.append(mo.md(_output(output)))
        elif cell.cell_type == 'raw':
            parts.append(mo.md(_code_fence(cell.source, 'text')))
    return mo.vstack(parts, gap=1)
