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
    from io import BytesIO
    from PIL import Image
    buffer = BytesIO()
    Image.new("RGB", (1, 1)).save(buffer, format="PNG")
    data = {"image/png": base64.b64encode(buffer.getvalue()).decode(), p.MIME: {"bad": 1}, "text/plain": "fallback"}
    result = resolve_output({"data": data}, RenderOptions(interactive_plotly=True))
    assert result.html.startswith("<img")


def test_options():
    with pytest.raises(ValueError):
        RenderOptions(interactive_plotly=1)


def typed(fmt, values, dtype, shape=None):
    import base64
    import struct
    value = {"dtype": dtype, "bdata": base64.b64encode(struct.pack("<" + fmt * len(values), *values)).decode()}
    if shape is not None:
        value["shape"] = shape
    return value


@pytest.mark.parametrize("fmt,dtype,values", [
    ("b","i1",[-1,2]), ("B","u1",[0,255]), ("h","i2",[-1000,2]),
    ("H","u2",[0,65535]), ("i","i4",[-100000,2]), ("I","u4",[0,4294967295]),
    ("f","f4",[1.5,2.5]), ("d","f8",[1.5,2.5])])
def test_typed_arrays(fmt,dtype,values):
    value = payload()
    value["data"][0]["x"] = typed(fmt, values, dtype)
    result = p.build_plotly(value)
    assert result is not None
    assert json.loads(result.figure_json)["data"][0]["x"] == values


def test_typed_matrix():
    value = {"data":[{"type":"heatmap","z":typed("h",[1,2,3,4],"i2","2, 2")}]}
    assert json.loads(p.build_plotly(value).figure_json)["data"][0]["z"] == [[1,2],[3,4]]


@pytest.mark.parametrize("value", [
    {"dtype":"i8","bdata":"AAAA"}, {"dtype":"i1","bdata":"!!!"},
    {"dtype":"i1","bdata":"AQ==","shape":"2"},
    {"dtype":"i1","bdata":"AQ==","shape":"1, 1"},
    {"dtype":"i1","bdata":"AQ==","extra":"bad"},
    {"dtype":[],"bdata":"AQ=="}, {"dtype":"i1","bdata":1},
    {"dtype":"i1","bdata":"AQ==","shape":"9999999"},
    {"dtype":"i2","bdata":"AQ=="}, typed("d",[float("inf")],"f8"),
])
def test_bad_typed_array(value):
    chart = payload()
    chart["data"][0]["x"] = value
    assert p.build_plotly(chart) is None


def test_typed_budget(monkeypatch):
    monkeypatch.setattr(p,"MAX_POINTS",1)
    assert p.build_plotly({"data":[{"x":typed("i",[1,2],"i4")}]}) is None


@pytest.mark.parametrize("kind", ["scatter","line","bar","histogram","box"])
def test_actual_plotly_express(kind):
    import pandas as pd
    import plotly.express as px
    df = pd.DataFrame({"x":[1,2,3,4], "y":[2.5,3.5,4.5,5.5], "group":["A","A","B","B"]})
    fig = getattr(px,kind)(df,x="x",y="y",color="group",title="Actual Express")
    saved = json.loads(fig.to_json())
    result = p.build_plotly(saved)
    assert result is not None, p.validate(saved)
    assert len(json.loads(result.figure_json)["data"]) == len(fig.data)


def test_hover_markup_rejected():
    chart = payload()
    chart["data"][0]["hovertemplate"] = "x=%{x}<br>y=%{y}<extra></extra>"
    assert p.build_plotly(chart) is not None
    chart["data"][0]["hovertemplate"] = "<br><img src='https://example.invalid'>"
    assert p.build_plotly(chart) is None


@pytest.mark.parametrize("kind,extra", [("bar", {"textposition":"auto"}), ("box", {"boxpoints":"outliers", "notched":False, "quartilemethod":"linear"})])
def test_express_display_options(kind, extra):
    value = payload(kind)
    value["data"][0].update(extra)
    assert p.build_plotly(value) is not None


def test_box_coordinate_origins_preserved():
    value = payload("box")
    value["data"][0].update(x0="Group A", y0=0)
    result = p.build_plotly(value)
    assert result is not None
    trace = json.loads(result.figure_json)["data"][0]
    assert trace["x0"] == "Group A"
    assert trace["y0"] == 0


@pytest.mark.parametrize("value", ["<img src='https://example.invalid'>", {"url":"https://example.invalid"}, [1,2], float("inf"), True])
def test_box_unsafe_coordinate_origin(value):
    chart = payload("box")
    chart["data"][0]["x0"] = value
    assert p.build_plotly(chart) is None
