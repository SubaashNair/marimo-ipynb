"""Read-only notebook rendering; never executes notebook code."""
from .loader import load_notebook
from .config import RenderOptions
from .registry import resolve_output
from .adapters.html import to_html
from .adapters.marimo import to_marimo
from .registry import render_output as _output
from .renderers.image import _image_data, _resolve
from .renderers.markdown import _markdown, _native_markdown, _native_parts, _safe_math
from .renderers.code import _code_fence
from .renderers.text import _pre


def render_html(path, *, show_code=True, show_outputs=True, options=None):
    """Produce static HTML from a local notebook, without importing marimo."""
    options = options if options is not None else RenderOptions()
    path, notebook = load_notebook(path)
    parts = []
    for cell in notebook.cells:
        if cell.cell_type == 'markdown':
            parts.append(_markdown(cell.source, path.parent, cell.get('attachments', {})))
        elif cell.cell_type == 'code':
            if show_code:
                parts.append(_pre(cell.source))
            if show_outputs:
                parts.extend(to_html(resolve_output(out, options, native=False)) for out in cell.get('outputs', []))
        elif cell.cell_type == 'raw':
            parts.append(_pre(cell.source))
    return '<div class="marimo-ipynb">' + '\n'.join(parts) + '</div>'

def read_ipynb(path, *, show_code=True, show_outputs=True, options=None):
    """Display a local notebook with native marimo layout and typography."""
    import marimo as mo

    options = options if options is not None else RenderOptions()
    path, notebook = load_notebook(path)
    parts = []
    language = notebook.metadata.get('language_info', {}).get('name', 'python')
    # Do not interpolate arbitrary notebook metadata into a Markdown fence.
    if language not in {'python', 'r', 'julia', 'sql', 'bash', 'javascript'}:
        language = 'text'
    for cell in notebook.cells:
        if cell.cell_type == 'markdown':
            parts.extend(mo.md(part) for part in _native_parts(cell.source, path.parent, cell.get('attachments', {})))
        elif cell.cell_type == 'code':
            if show_code:
                parts.append(mo.md(_code_fence(cell.source, language)))
            if show_outputs:
                for output in cell.get('outputs', []):
                    parts.append(to_marimo(resolve_output(output, options), mo, options))
        elif cell.cell_type == 'raw':
            parts.append(mo.md(_code_fence(cell.source, 'text')))
    return mo.vstack(parts, gap=1)
