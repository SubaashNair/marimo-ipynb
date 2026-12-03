"""Read-only notebook rendering; never executes notebook code."""
from .loader import load_notebook
from .limits import rendering_budget, charge
from .config import RenderOptions
from .registry import resolve_output
from .adapters.html import to_html
from .models import HtmlResult, PlotlyData
import json
from .adapters.marimo import to_marimo
from .registry import render_output as _output
from .renderers.image import _image_data, _resolve
from .renderers.markdown import _markdown, _native_markdown, _native_parts, _safe_math
from .renderers.code import _code_fence
from .renderers.text import _pre


def _account(result):
    if isinstance(result, HtmlResult):
        charge(len(result.html.encode("utf-8")))
    elif isinstance(result, PlotlyData):
        charge(len(result.figure_json.encode("utf-8")) + len(result.fallback_html.encode("utf-8")))
    else:
        charge(len(json.dumps([result.columns, result.rows], ensure_ascii=True).encode("utf-8")))
    return result


def _account_text(value):
    charge(len(value.encode("utf-8")))
    return value


def render_html(path, *, show_code=True, show_outputs=True, options=None):
    """Produce static HTML from a local notebook, without importing marimo."""
    options = options if options is not None else RenderOptions()
    with rendering_budget(options.limits):
        path, notebook = load_notebook(path, options.limits)
        parts = []
        for cell in notebook.cells:
            if cell.cell_type == 'markdown':
                parts.append(_account_text(_markdown(cell.source, path.parent, cell.get('attachments', {}))))
            elif cell.cell_type == 'code':
                if show_code:
                    parts.append(_account_text(_pre(cell.source)))
                if show_outputs:
                    parts.extend(_account_text(to_html(resolve_output(out, options, native=False))) for out in cell.get('outputs', []))
            elif cell.cell_type == 'raw':
                parts.append(_account_text(_pre(cell.source)))
        return '<div class="marimo-ipynb">' + '\n'.join(parts) + '</div>'


def read_ipynb(path, *, show_code=True, show_outputs=True, options=None):
    """Display a local notebook with native marimo layout and typography."""
    import marimo as mo

    options = options if options is not None else RenderOptions()
    with rendering_budget(options.limits):
        path, notebook = load_notebook(path, options.limits)
        parts = []
        language = notebook.metadata.get('language_info', {}).get('name', 'python')
        # Do not interpolate arbitrary notebook metadata into a Markdown fence.
        if language not in {'python', 'r', 'julia', 'sql', 'bash', 'javascript'}:
            language = 'text'
        for cell in notebook.cells:
            if cell.cell_type == 'markdown':
                parts.extend(mo.md(_account_text(part)) for part in _native_parts(cell.source, path.parent, cell.get('attachments', {})))
            elif cell.cell_type == 'code':
                if show_code:
                    parts.append(mo.md(_account_text(_code_fence(cell.source, language))))
                if show_outputs:
                    for output in cell.get('outputs', []):
                        parts.append(to_marimo(_account(resolve_output(output, options)), mo, options))
            elif cell.cell_type == 'raw':
                parts.append(mo.md(_account_text(_code_fence(cell.source, 'text'))))
        return mo.vstack(parts, gap=1)

