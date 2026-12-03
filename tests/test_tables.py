import nbformat
import pytest
from types import SimpleNamespace
from marimo_ipynb import RenderOptions, read_ipynb
from marimo_ipynb.reader import render_html
from marimo_ipynb.renderers import table
from marimo_ipynb.models import TableData, HtmlResult
from marimo_ipynb.registry import resolve_output
from marimo_ipynb.adapters.html import to_html
from marimo_ipynb.adapters.marimo import to_marimo

MIME = "application/vnd.dataresource+json"
HTML = '<div><style scoped>.dataframe { color: red; }</style><table border="1" class="dataframe"><thead><tr><th></th><th>Code</th><th>Code</th></tr></thead><tbody><tr><th>0</th><td>001</td><td>A &amp; B</td></tr></tbody></table></div>'
JSON = {"schema": {"fields": [{"name": "ID"}, {"name": "Value"}]}, "data": [{"ID": "001", "Value": 12}, {"ID": "002", "Value": None}]}
OPT = RenderOptions(rich_tables=True)

def test_html_snapshot():
    t = table.render_table(HTML, "text/html")
    assert t.columns == ("Index", "Code", "Code (2)")
    assert t.rows == (("0", "001", "A & B"),)
    assert t.source == "pandas-html"
    h = to_html(t)
    assert "A &amp; B" in h and "<style" not in h and "001" in h

def test_json_snapshot():
    t = table.render_table(JSON, MIME)
    assert t.rows == (("001", 12), ("002", None))
    assert t.columns == ("ID", "Value")
    assert t.source == "structured"
    assert "<td></td>" in to_html(t)

@pytest.mark.parametrize("payload", [None, {}, {"schema": {}, "data": []},
    {"schema": {"fields": []}, "data": []},
    {"schema": {"fields": [None]}, "data": []},
    {"schema": {"fields": [{"name": "x"}, {"name": "x"}]}, "data": []},
    {"schema": {"fields": [{"name": "x"}]}, "data": [None]},
    {"schema": {"fields": [{"name": "x"}]}, "data": [{"y": 1}]}])
def test_bad_json(payload):
    assert table.render_table(payload, MIME) is None

@pytest.mark.parametrize("value", ["<script>bad()</script>", "\x00", "a"*8193, {}, [], float("nan"), float("inf")])
def test_bad_scalar(value):
    assert table.render_table({"schema": {"fields": [{"name": "x"}]}, "data": [{"x": value}]}, MIME) is None

@pytest.mark.parametrize("value,expected", [(True,True),(1.5,1.5),(2**60,str(2**60))])
def test_scalar_types(value, expected):
    assert table.scalar(value) == expected

@pytest.mark.parametrize("payload", [None, "plain", '<table><tr><td>x</td></tr></table>',
    HTML.replace("001", '<img src="https://example.invalid/x" onerror="bad()">'),
    HTML.replace("001", '&lt;script&gt;bad()&lt;/script&gt;'),
    HTML.replace("<td>001", '<td onclick="bad()">001'),
    HTML.replace("<td>001", '<td colspan="2">001'),
    HTML.replace("</table>", ""),
    HTML.replace("</table>", "</table><table class='dataframe'></table>"),
    HTML.replace("<td>001</td>", ""),
    HTML.replace("</thead>", "<tr><th>x</th></tr></thead>"),
    HTML.replace("001", "<br/>"),
    HTML.replace("</div>", "unexpected</div>")])
def test_rejected_html(payload):
    assert table.render_table(payload, "text/html") is None

def test_limits(monkeypatch):
    monkeypatch.setattr(table, "MAX_BYTES", 10)
    assert table.render_table(HTML, "text/html") is None
    assert table.render_table(JSON, MIME) is None
    monkeypatch.setattr(table, "MAX_BYTES", 100000)
    monkeypatch.setattr(table, "MAX_ROWS", 0)
    assert table.render_table(JSON, MIME) is None
    assert table.render_table(HTML, "text/html") is None
    monkeypatch.setattr(table, "MAX_ROWS", 100)
    monkeypatch.setattr(table, "MAX_COLUMNS", 1)
    assert table.render_table(HTML, "text/html") is None
    assert table.render_table(JSON, MIME) is None
    monkeypatch.setattr(table, "MAX_COLUMNS", 100)
    monkeypatch.setattr(table, "MAX_CELLS", 1)
    assert table.render_table(JSON, MIME) is None

@pytest.mark.parametrize("kwargs", [{"rich_tables": 1}, {"table_page_size": True}, {"table_page_size": 0}, {"table_page_size": 101}])
def test_options(kwargs):
    with pytest.raises(ValueError):
        RenderOptions(**kwargs)

def test_dispatch_and_fallback():
    out = {"output_type": "display_data", "data": {"text/plain": "fallback", "text/html": HTML, MIME: JSON}}
    assert isinstance(resolve_output(out, RenderOptions()), HtmlResult)
    assert resolve_output(out, OPT).source == "structured"
    out["data"][MIME] = {}
    assert resolve_output(out, OPT).source == "pandas-html"
    out["data"]["text/html"] = "<script>bad()</script>"
    assert "fallback" in resolve_output(out, OPT).html
    assert "Saved stderr" in resolve_output({"output_type": "stream", "name": "stderr", "text": "x"}, OPT).html

def test_adapter_and_reader(tmp_path, monkeypatch):
    import sys
    calls = []
    def widget(data, **kwargs):
        calls.append((data, kwargs))
        return "widget"
    mo = SimpleNamespace(md=lambda s:s, vstack=lambda parts, gap:parts, ui=SimpleNamespace(table=widget))
    monkeypatch.setitem(sys.modules, "marimo", mo)
    p = tmp_path / "table.ipynb"
    nbformat.write(nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell("never_execute()", outputs=[nbformat.v4.new_output("display_data", data={MIME: JSON, "text/plain":"fallback"})])]), p)
    before = p.read_bytes()
    assert "fallback" in render_html(p)
    assert "<table>" in render_html(p, options=OPT)
    assert "<table>" not in render_html(p, show_outputs=False, options=OPT)
    read_ipynb(p, options=OPT)
    assert calls[0][0] == {"ID": ["001", "002"], "Value": [12, None]}
    assert calls[0][1]["show_search"] and calls[0][1]["pagination"]
    assert calls[0][1]["page_size"] == 20 and calls[0][1]["selection"] is None
    assert calls[0][1]["show_download"] is False
    assert p.read_bytes() == before
    assert "<table>" in to_marimo(TableData(("x",), (), "structured"), mo, OPT)
    assert to_marimo(HtmlResult("plain"), mo, OPT) == "plain"

def test_html_shape_budget_and_header_only(monkeypatch):
    empty = '<table class="dataframe"><thead><tr><th>Header</th></tr></thead><tbody></tbody></table>'
    assert table.render_table(empty, "text/html").rows == ()
    monkeypatch.setattr(table, "MAX_CELLS", 2)
    assert table.render_table(HTML, "text/html") is None


def test_css_is_discarded():
    payload = HTML.replace("color: red", "background: url(https://example.invalid/pixel)")
    result = table.render_table(payload, "text/html")
    assert result is not None
    assert "example.invalid" not in to_html(result)
