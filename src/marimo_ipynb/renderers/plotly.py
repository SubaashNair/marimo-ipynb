"""Strict, bounded subset of saved Plotly JSON; never forward arbitrary properties."""
import base64
import binascii
import struct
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


DTYPES = {"i1": "b", "u1": "B", "i2": "h", "u2": "H", "i4": "i", "u4": "I", "f4": "f", "f8": "d"}


def decode_array(value, budget, depth):
    if set(value) - {"dtype", "bdata", "shape"}:
        raise InvalidFigure("unsupported typed array property")
    dtype, encoded = value.get("dtype"), value.get("bdata")
    if not isinstance(dtype, str) or dtype not in DTYPES or not isinstance(encoded, str):
        raise InvalidFigure("invalid typed array")
    fmt = "<" + DTYPES[dtype]
    width = struct.calcsize(fmt)
    remaining = MAX_POINTS - budget[0]
    max_bytes = min(MAX_BYTES, remaining * width)
    if len(encoded) > 4 * ((max_bytes + 2) // 3):
        raise InvalidFigure("encoded array exceeds budget")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise InvalidFigure("invalid base64") from exc
    if len(raw) > max_bytes or len(raw) % width:
        raise InvalidFigure("invalid decoded size")
    count = len(raw) // width
    shape = value.get("shape")
    if shape is None:
        if depth != 1:
            raise InvalidFigure("matrix shape required")
        dims = (count,)
    else:
        if not isinstance(shape, str) or not re.fullmatch(r"[0-9]{1,6}(?:,\s*[0-9]{1,6})?", shape):
            raise InvalidFigure("invalid array shape")
        dims = tuple(int(part) for part in shape.split(","))
        if len(dims) != depth or any(d > MAX_POINTS for d in dims) or math.prod(dims) != count:
            raise InvalidFigure("shape mismatch")
    if depth == 2 and any(d == 0 for d in dims):
        raise InvalidFigure("empty matrix")
    budget[0] += count
    values = [number(item[0]) for item in struct.iter_unpack(fmt, raw)]
    if depth == 2:
        return [values[i:i+dims[1]] for i in range(0, count, dims[1])]
    return values


def array(value, budget, depth=1):
    if isinstance(value, dict):
        return decode_array(value, budget, depth)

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
    if not isinstance(value, dict):
        raise InvalidFigure("expected property object")
    unknown = set(value) - set(rules)
    if unknown:
        raise InvalidFigure("unsupported properties: " + ", ".join(sorted(str(k)[:80] for k in unknown)[:10]))
    return {key: rules[key](item) for key, item in value.items()}


def boolean(value):
    if type(value) is not bool:
        raise InvalidFigure("expected boolean")
    return value


def title(value):
    return {"text": text(value)} if isinstance(value, str) else mapping(value, {"text": text})


def hover_template(value):
    # Only the exact formatting tags emitted by ordinary Plotly Express.
    if not isinstance(value, str) or len(value) > MAX_TEXT:
        raise InvalidFigure("invalid hover template")
    text(value.replace("<br>", "").replace("<extra></extra>", ""))
    return value


def bounded_pair(value):
    if not isinstance(value, list) or len(value) != 2:
        raise InvalidFigure("expected pair")
    return [number(item) for item in value]


def axis(value):
    return mapping(value, {"title": title, "type": lambda v: choice(v, {"linear", "log", "date", "category", "-"}), "showgrid": boolean, "zeroline": boolean, "autorange": boolean, "anchor": lambda v: choice(v, {"x", "y"}), "domain": bounded_pair, "range": bounded_pair, "matches": lambda v: choice(v, {"x", "y"})})


def trace(value, budget):
    if not isinstance(value, dict):
        raise InvalidFigure("expected trace object")
    kind = choice(value.get("type", "scatter"), TYPES)
    rules = {
        "type": lambda v: choice(v, TYPES), "name": text, "showlegend": boolean,
        "x": lambda v: array(v, budget), "y": lambda v: array(v, budget),
        "opacity": number, "marker": lambda v: mapping(v, {"color": color, "size": number, "opacity": number, "symbol": lambda v: choice(v, {"circle", "square", "diamond", "cross", "x"} )}),
        "orientation": lambda v: choice(v, {"h", "v"}),
        "hovertemplate": hover_template, "legendgroup": text,
        "xaxis": lambda v: choice(v, {"x"}), "yaxis": lambda v: choice(v, {"y"}),
        "alignmentgroup": text, "offsetgroup": text,
    }
    if kind in {"bar", "box"}:
        rules["textposition"] = lambda v: choice(v, {"auto", "inside", "outside", "none"})
    if kind == "box":
        rules["x0"] = scalar
        rules["y0"] = scalar
        rules["boxpoints"] = lambda v: v if v is False else choice(v, {"all", "outliers", "suspectedoutliers"})
        rules["notched"] = boolean
        rules["quartilemethod"] = lambda v: choice(v, {"linear", "inclusive", "exclusive"})
    if kind in {"bar", "histogram"}:
        rules["marker"] = lambda v: mapping(v, {"color": color, "opacity": number, "pattern": lambda v: mapping(v, {"shape": lambda v: choice(v, {"", "/", "\\", "x", "-", "|", "+", "."})})})
    if kind == "scatter":
        rules.update(mode=lambda v: choice(v, {"lines", "markers", "lines+markers"}), line=lambda v: mapping(v, {"color": color, "width": number, "dash": lambda v: choice(v, {"solid", "dot", "dash", "longdash", "dashdot", "longdashdot"})}))
    if kind == "heatmap":
        rules["z"] = lambda v: array(v, budget, depth=2)
    if kind == "histogram":
        rules["bingroup"] = text
        rules["histfunc"] = lambda v: choice(v, {"count", "sum", "avg", "min", "max"})
        rules["histnorm"] = lambda v: choice(v, {"", "percent", "probability", "density", "probability density"})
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
        "boxmode": lambda v: choice(v, {"group", "overlay"}),
        "bargap": number, "bargroupgap": number,
        "autosize": boolean, "dragmode": lambda v: choice(v, {"zoom", "pan", "select", "lasso"}),
        "legend": lambda v: mapping(v, {"title": title, "tracegroupgap": number}),
        "margin": lambda v: mapping(v, {"l": number, "r": number, "t": number, "b": number, "pad": number})})
    # Bound serialized output incrementally before joining it.
    chunks = []
    size = 0
    for chunk in json.JSONEncoder(ensure_ascii=True, allow_nan=False).iterencode({"data": traces, "layout": layout}):
        size += len(chunk)
        if size > MAX_BYTES:
            raise InvalidFigure("figure exceeds byte budget")
        chunks.append(chunk)
    encoded = ''.join(chunks)
    if len(encoded) > MAX_BYTES:
        raise InvalidFigure("figure exceeds byte budget")
    return encoded


def build_plotly(payload):
    try:
        encoded = validate(payload)
        from plotly.graph_objects import Figure
        Figure(json.loads(encoded))  # raises on figures Plotly rejects
        return PlotlyData(figure_json=encoded)
    except (InvalidFigure, ImportError, ValueError, OverflowError, TypeError):
        return None
