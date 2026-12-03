"""Strict, bounded subset of saved Plotly JSON; never forward arbitrary properties."""
import json
import math
import re
from ..models import PlotlyData

MIME = "application/vnd.plotly.v1+json"
MAX_BYTES = 5 * 1024 * 1024
MAX_POINTS = 100000
MAX_TRACES = 50
MAX_TEXT = 4096
TYPES = {"scatter", "bar", "histogram", "box", "heatmap"}
COLORS = re.compile(r"(?:#[0-9a-fA-F]{3,8}|[a-zA-Z]{1,24}|rgba?\([0-9., %]+\))\Z")
LABEL = re.compile(r"[^<>&\x00-\x1f]*\Z")


class InvalidFigure(ValueError):
    pass


def text(value):
    if not isinstance(value, str) or len(value) > MAX_TEXT or not LABEL.fullmatch(value):
        raise InvalidFigure("unsafe label")
    return value


def number(value):
    if type(value) not in (int, float) or abs(value) > 2**53 or not math.isfinite(value):
        raise InvalidFigure("invalid number")
    return value


def scalar(value):
    if value is None:
        return None
    if isinstance(value, str):
        return text(value)
    return number(value)


def array(value, budget, depth=1):
    if not isinstance(value, list) or len(value) > MAX_POINTS:
        raise InvalidFigure("expected bounded array")
    result = []
    for item in value:
        if depth == 2:
            result.append(array(item, budget))
        else:
            budget[0] += 1
            if budget[0] > MAX_POINTS:
                raise InvalidFigure("point budget exceeded")
            result.append(scalar(item))
    return result


def color(value):
    if not isinstance(value, str) or len(value) > 100 or not COLORS.fullmatch(value):
        raise InvalidFigure("unsupported color")
    return value


def choice(value, allowed):
    if not isinstance(value, str) or value not in allowed:
        raise InvalidFigure("unsupported option")
    return value


def mapping(value, rules):
    if not isinstance(value, dict) or any(key not in rules for key in value):
        raise InvalidFigure("unsupported property")
    return {key: rules[key](item) for key, item in value.items()}


def boolean(value):
    if type(value) is not bool:
        raise InvalidFigure("expected boolean")
    return value


def title(value):
    return {"text": text(value)} if isinstance(value, str) else mapping(value, {"text": text})


def axis(value):
    return mapping(value, {"title": title, "type": lambda v: choice(v, {"linear", "log", "date", "category", "-"}), "showgrid": boolean, "zeroline": boolean, "autorange": boolean})


def trace(value, budget):
    if not isinstance(value, dict):
        raise InvalidFigure("expected trace object")
    kind = choice(value.get("type", "scatter"), TYPES)
    rules = {
        "type": lambda v: choice(v, TYPES), "name": text, "showlegend": boolean,
        "x": lambda v: array(v, budget), "y": lambda v: array(v, budget),
        "opacity": number, "marker": lambda v: mapping(v, {"color": color, "size": number, "opacity": number}),
        "orientation": lambda v: choice(v, {"h", "v"}),
    }
    if kind == "scatter":
        rules.update(mode=lambda v: choice(v, {"lines", "markers", "lines+markers"}), line=lambda v: mapping(v, {"color": color, "width": number}))
    if kind == "heatmap":
        rules["z"] = lambda v: array(v, budget, depth=2)
    if kind == "histogram":
        rules["nbinsx"] = number
        rules["nbinsy"] = number
    result = mapping(value, rules)
    result["type"] = kind
    if not any(key in result for key in ("x", "y", "z")):
        raise InvalidFigure("missing data")
    return result


def validate(payload):
    if not isinstance(payload, dict) or set(payload) - {"data", "layout"}:
        raise InvalidFigure("unsupported figure envelope")
    data = payload.get("data")
    if not isinstance(data, list) or not 1 <= len(data) <= MAX_TRACES:
        raise InvalidFigure("invalid trace count")
    budget = [0]
    traces = [trace(item, budget) for item in data]
    layout = payload.get("layout", {})
    # Plotly-generated default template is not needed for the saved data.
    # Discard it entirely, never pass its nested properties to Plotly.
    if isinstance(layout, dict):
        layout = {k: v for k, v in layout.items() if k != "template"}
    layout = mapping(layout, {"title": title, "xaxis": axis, "yaxis": axis,
        "showlegend": boolean, "barmode": lambda v: choice(v, {"group", "stack", "relative", "overlay"}),
        "hovermode": lambda v: choice(v, {"closest", "x", "y", "x unified", "y unified"}),
        "autosize": boolean})
    encoded = json.dumps({"data": traces, "layout": layout}, ensure_ascii=True, allow_nan=False)
    if len(encoded) > MAX_BYTES:
        raise InvalidFigure("figure exceeds byte budget")
    return encoded


def build_plotly(payload):
    try:
        encoded = validate(payload)
        from plotly.graph_objects import Figure
        figure = Figure(json.loads(encoded))
        return PlotlyData(figure_json=encoded)
    except (InvalidFigure, ImportError, ValueError, OverflowError, TypeError):
        return None
