import json
import sys
from types import SimpleNamespace

import pytest
from marimo_ipynb import RenderOptions
from marimo_ipynb.models import PlotlyData, HtmlResult
from marimo_ipynb.registry import resolve_output
from marimo_ipynb.renderers import plotly as p
from marimo_ipynb.adapters.marimo import to_marimo
from marimo_ipynb.adapters.html import to_html


def payload(kind="scatter"):
    return {"data": [{"type": kind, "x": [1, 2], "y": [3, 4]}], "layout": {"title": {"text": "Sales"}}}


@pytest.mark.parametrize("kind", sorted(p.TYPES))
def test_supported(kind):
    value = payload(kind)
    if kind == "heatmap":
        value["data"][0]["z"] = [[1, 2], [3, 4]]
    result = p.build_plotly(value)
    assert isinstance(result, PlotlyData)
    assert json.loads(result.figure_json)["data"][0]["type"] == kind


def test_valid_options():
    value = payload()
    value["data"][0].update(name="Series A", mode="lines+markers", showlegend=True, opacity=0.5,
                           marker={"color": "#123456", "size": 5, "opacity": 0.5}, line={"color": "red", "width": 2})
    value["layout"].update(title="Chart", template={"layout": {"images": [{"source": "https://example.invalid"}]}},
                           xaxis={"title": "X", "type": "linear", "showgrid": True, "zeroline": False, "autorange": True},
                           yaxis={"title": {"text": "Y"}}, showlegend=True, autosize=True, hovermode="closest", barmode="group")
    result = p.build_plotly(value)
    assert result and "example.invalid" not in result.figure_json
    assert "template" not in json.loads(result.figure_json)["layout"]
    assert p.scalar(None) is None
    assert p.scalar("001") == "001"


@pytest.mark.parametrize("bad", [None, [], {}, {"data": []}, {"data": [{}]}, {"data": [None]}, {"data": [{"type": "scattergeo", "x": [1]}]}, {"data": [{"type": 5, "x": [1]}]}, {"data": [{"x": {"bdata": "AAAA", "dtype": "f8"}}]}, {"data": [{"x": [float("nan")]}]}, {"data": [{"x": [True]}]}, {"data": [{"x": [2**60]}]}, {"data": [{"x": ["<script>"]}]}, {"data": [{"x": ["a"*4097]}]}, {"data": [{"x": [1], "marker": {"color": "url(https://example.invalid)"}}]}, {"data": [{"x": [1], "showlegend": 1}]}, {"data": [{"x": [1], "mode": "bad"}]}, {"data": [{"x": [1], "hovertemplate": "<img>"}]}, {"data": [{"x": [1]}], "layout": {"images": [{"source": "https://example.invalid"}]}}, {"data": [{"x": [1]}], "frames": []}, {"data": [{"x": [1], "opacity": 2}]}])
def test_rejected(bad):
    assert p.build_plotly(bad) is None


def test_limits(monkeypatch):
    monkeypatch.setattr(p, "MAX_POINTS", 3)
    assert p.build_plotly(payload()) is None
    monkeypatch.setattr(p, "MAX_POINTS", 100)
    monkeypatch.setattr(p, "MAX_TRACES", 0)
    assert p.build_plotly(payload()) is None
    monkeypatch.setattr(p, "MAX_TRACES", 50)
    monkeypatch.setattr(p, "MAX_BYTES", 10)
    assert p.build_plotly(payload()) is None


def test_dispatch_and_adapters(monkeypatch):
    output = {"output_type": "display_data", "data": {p.MIME: payload(), "text/plain": "saved fallback"}}
    opt = RenderOptions(interactive_plotly=True)
    assert isinstance(resolve_output(output, RenderOptions()), HtmlResult)
    assert isinstance(resolve_output(output, opt, native=False), HtmlResult)
    result = resolve_output(output, opt)
    assert isinstance(result, PlotlyData)
    assert "saved fallback" in to_html(result)
    mo = SimpleNamespace(ui=SimpleNamespace(plotly=lambda figure: figure))
    assert len(to_marimo(result, mo, opt).data) == 1
    monkeypatch.setitem(sys.modules, "plotly.graph_objects", None)
    assert isinstance(resolve_output(output, opt), HtmlResult)


def test_raster_fallback():
    import base64
    data = {"image/png": base64.b64encode(b"\x89PNG\r\n\x1a\nfixture").decode(), p.MIME: {"bad": 1}, "text/plain": "fallback"}
    result = resolve_output({"data": data}, RenderOptions(interactive_plotly=True))
    assert result.html.startswith("<img")


def test_options():
    with pytest.raises(ValueError):
        RenderOptions(interactive_plotly=1)
