"""Static adapter: render only library-generated HTML or escaped table data."""
from html import escape
from ..models import HtmlResult


def to_html(result):
    if isinstance(result, HtmlResult):
        return result.html
    headers = "".join("<th>" + escape(col) + "</th>" for col in result.columns)
    rows = "".join("<tr>" + "".join("<td>" + escape("" if value is None else str(value)) + "</td>" for value in row) + "</tr>" for row in result.rows)
    return f'<p>Saved table snapshot ({len(result.rows)} rows)</p><table><thead><tr>{headers}</tr></thead><tbody>{rows}</tbody></table>'
