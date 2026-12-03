"""Read-only notebook rendering; never executes notebook code."""
from .loader import load_notebook
from .limits import rendering_budget, charge, tracked_cells
from .diagnostics import collect
from .presentation import PresentationOptions, HeadingIndex, style_images, details, cell_label
from .config import RenderOptions
from .registry import resolve_output
from .adapters.html import to_html
from .models import HtmlResult, PlotlyData
import json
from .adapters.marimo import to_marimo
from .registry import render_output as _output  # noqa: F401  # legacy private alias
from .renderers.image import _image_data, _resolve  # noqa: F401  # private aliases kept for tests
from .renderers.markdown import _markdown, _native_markdown, _native_parts, _safe_math  # noqa: F401  # private aliases kept for tests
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
    with rendering_budget(options.limits, cache_enabled=options.cache_images):
        path, notebook = load_notebook(path, options.limits)
        if options.presentation != PresentationOptions():
            return _present_html(path, notebook, options, show_code, show_outputs)
        parts = []
        for cell in tracked_cells(notebook.cells, show_code, show_outputs):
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
    with rendering_budget(options.limits, cache_enabled=options.cache_images):
        path, notebook = load_notebook(path, options.limits)
        if options.presentation != PresentationOptions():
            return _present_native(path, notebook, options, show_code, show_outputs, mo)
        parts = []
        language = notebook.metadata.get('language_info', {}).get('name', 'python')
        # Do not interpolate arbitrary notebook metadata into a Markdown fence.
        if language not in {'python', 'r', 'julia', 'sql', 'bash', 'javascript'}:
            language = 'text'
        for cell in tracked_cells(notebook.cells, show_code, show_outputs):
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



def _present_html(path, notebook, options, show_code, show_outputs):
    p = options.presentation
    index = HeadingIndex()
    parts = []
    for number, cell in enumerate(tracked_cells(notebook.cells, show_code, show_outputs), 1):
        content = []
        if cell.cell_type == "markdown":
            markup = style_images(_markdown(cell.source, path.parent, cell.get("attachments", {})), p)
            content.append(_account_text(index.add(markup) if p.show_toc else markup))
        elif cell.cell_type == "raw":
            content.append(_account_text(_pre(cell.source)))
        elif cell.cell_type == "code":
            if show_code:
                code = _pre(cell.source)
                content.append(_account_text(details("Code", code) if p.collapse_code else code))
            if show_outputs:
                outputs = []
                for output in cell.get("outputs", []):
                    markup = style_images(to_html(resolve_output(output, options, native=False)), p)
                    outputs.append(_account_text(markup))
                if outputs:
                    markup = "\n".join(outputs)
                    if p.collapse_outputs:
                        charge(len(details("Saved outputs", "").encode("utf-8")))
                        markup = details("Saved outputs", markup)
                    charge(len(outputs) - 1)
                    content.append(markup)
        if content:
            label = cell_label(number) if p.show_cell_numbers else ""
            opening = '<section style="margin-bottom:' + str(p.cell_spacing*8) + 'px">' + label
            closing = "</section>"
            charge(len((opening + closing).encode("utf-8")) + len(content) - 1)
            parts.append(opening + "\n".join(content) + closing)
    if p.show_toc:
        parts.insert(0, _account_text(index.toc()))
    opening, closing = '<div class="marimo-ipynb">', "</div>"
    charge(len(opening + closing) + max(0, len(parts) - 1))
    return opening + "\n".join(parts) + closing


def _present_native(path, notebook, options, show_code, show_outputs, mo):
    p = options.presentation
    index = HeadingIndex()
    cells = []
    language = notebook.metadata.get("language_info", {}).get("name", "python")
    if language not in {"python", "r", "julia", "sql", "bash", "javascript"}:
        language = "text"
    for number, cell in enumerate(tracked_cells(notebook.cells, show_code, show_outputs), 1):
        parts = []
        if cell.cell_type == "markdown":
            for part in _native_parts(cell.source, path.parent, cell.get("attachments", {}),
                                      enhanced_math=p.enhanced_math):
                # Only transform sanitized HTML segments, not native code/math.
                if part.startswith("<"):
                    part = style_images(part, p)
                    if p.show_toc:
                        part = index.add(part)
                parts.append(mo.md(_account_text(part)))
        elif cell.cell_type == "raw":
            parts.append(mo.md(_account_text(_code_fence(cell.source, "text"))))
        elif cell.cell_type == "code":
            if show_code:
                code = mo.md(_account_text(_code_fence(cell.source, language)))
                parts.append(mo.accordion({"Code": code}) if p.collapse_code else code)
            if show_outputs:
                outputs = []
                for output in cell.get("outputs", []):
                    result = resolve_output(output, options)
                    if isinstance(result, HtmlResult):
                        result = HtmlResult(style_images(result.html, p))
                    outputs.append(to_marimo(_account(result), mo, options))
                if outputs:
                    parts.append(mo.accordion({"Saved outputs": mo.vstack(outputs, gap=p.cell_spacing)})
                                 if p.collapse_outputs else mo.vstack(outputs, gap=p.cell_spacing))
        if parts:
            if p.show_cell_numbers:
                parts.insert(0, mo.md(_account_text(cell_label(number))))
            cells.append(mo.vstack(parts, gap=p.cell_spacing))
    if p.show_toc and index.entries:
        cells.insert(0, mo.Html(_account_text(index.toc())))
    return mo.vstack(cells, gap=p.cell_spacing)

def read_ipynb_with_diagnostics(path, *, show_code=True, show_outputs=True, options=None):
    """Render once and return content plus immutable, content-free diagnostics."""
    return collect(read_ipynb,path,show_code=show_code,show_outputs=show_outputs,options=options)


def render_html_with_diagnostics(path, *, show_code=True, show_outputs=True, options=None):
    """Static equivalent of read_ipynb_with_diagnostics."""
    return collect(render_html,path,show_code=show_code,show_outputs=show_outputs,options=options)
