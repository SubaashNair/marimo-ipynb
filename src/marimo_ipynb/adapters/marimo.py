"""Native Marimo adapter, separate from MIME extraction."""
from ..models import HtmlResult
from .html import to_html


def to_marimo(result, mo, options):
    if isinstance(result, HtmlResult):
        return mo.md(result.html)
    if not result.rows:
        return mo.md(to_html(result))
    columns = {name: [row[i] for row in result.rows] for i, name in enumerate(result.columns)}
    widget = mo.ui.table(columns, pagination=True, page_size=options.table_page_size,
                         selection=None, show_search=True, show_download=False,
                         show_column_summaries=False, show_data_types=False)
    return mo.vstack([mo.md(f"Saved table snapshot ({len(result.rows)} rows)"), widget], gap=1)
