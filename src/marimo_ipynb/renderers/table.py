"""Bounded extraction of saved table snapshots; never reuse notebook HTML."""
from html.parser import HTMLParser
import math

from ..models import TableData

MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 10000
MAX_COLUMNS = 100
MAX_CELLS = 100000
MAX_TEXT = 8192


class InvalidTable(ValueError):
    pass


def safe_text(value):
    # Conservatively reject markup-bearing strings in native table data.
    if len(value) > MAX_TEXT or "<" in value or "\x00" in value:
        raise InvalidTable("unsafe or oversized text")
    return value


def scalar(value):
    if isinstance(value, str):
        return safe_text(value)
    if value is None or type(value) is bool:
        return value
    if type(value) is int:
        return value if abs(value) <= 2**53 - 1 else safe_text(str(value))
    if type(value) is float and math.isfinite(value):
        return value
    raise InvalidTable("unsupported cell value")


def check_shape(nrows, ncols):
    if not 1 <= ncols <= MAX_COLUMNS or nrows > MAX_ROWS or nrows * ncols > MAX_CELLS:
        raise InvalidTable("table exceeds limits")


def unique_columns(labels):
    used = set()
    result = []
    for label in labels:
        label = safe_text(label) or "Index"
        candidate = label
        number = 2
        while candidate in used:
            candidate = f"{label} ({number})"
            number += 1
        used.add(candidate)
        result.append(candidate)
    return tuple(result)


def from_json(payload):
    if not isinstance(payload, dict):
        raise InvalidTable("expected object")
    schema, data = payload.get("schema"), payload.get("data")
    if not isinstance(schema, dict) or not isinstance(data, list):
        raise InvalidTable("expected schema and records")
    fields = schema.get("fields")
    if not isinstance(fields, list):
        raise InvalidTable("expected fields")
    check_shape(len(data), len(fields))
    names = []
    for field in fields:
        if not isinstance(field, dict) or not isinstance(field.get("name"), str):
            raise InvalidTable("invalid field")
        names.append(safe_text(field["name"]))
    if len(set(names)) != len(names):
        raise InvalidTable("duplicate structured field")
    keys = set(names)
    rows = []
    size = sum(len(name.encode("utf-8")) for name in names)
    for record in data:
        if not isinstance(record, dict) or set(record) != keys:
            raise InvalidTable("record does not match schema")
        row = tuple(scalar(record[name]) for name in names)
        size += sum(len(str(v).encode("utf-8")) for v in row)
        if size > MAX_BYTES:
            raise InvalidTable("table exceeds text budget")
        rows.append(row)
    return TableData(unique_columns(names), tuple(rows), "structured")


class PandasParser(HTMLParser):
    """Accept a single rectangular pandas dataframe, not general HTML."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.table_seen = False
        self.headers = []
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        parent = self.stack[-1] if self.stack else None
        allowed = {
            "div": (None,), "style": (None, "div"),
            "table": (None, "div"), "thead": ("table",),
            "tbody": ("table",), "tr": ("thead", "tbody"),
            "th": ("tr",), "td": ("tr",),
        }
        if tag not in allowed or parent not in allowed[tag]:
            raise InvalidTable("unsupported HTML structure")
        for key, _value in attrs:
            if key not in {"class", "id", "border", "style", "scoped"}:
                raise InvalidTable("unsupported HTML attribute")
        if tag == "table":
            if self.table_seen or "dataframe" not in (dict(attrs).get("class") or "").split():
                raise InvalidTable("not a single dataframe table")
            self.table_seen = True
        elif tag == "tr":
            self.row = []
        elif tag in {"th", "td"}:
            self.cell = []
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            raise InvalidTable("unbalanced HTML")
        self.stack.pop()
        if tag in {"th", "td"}:
            self.row.append(safe_text("".join(self.cell).strip()))
            self.cell = None
            if len(self.row) > MAX_COLUMNS:
                raise InvalidTable("too many columns")
        elif tag == "tr":
            if self.stack[-1] == "thead":
                self.headers.append(tuple(self.row))
                if len(self.headers) != 1:
                    raise InvalidTable("multi-level headers unsupported")
            else:
                if not self.headers or len(self.row) != len(self.headers[0]):
                    raise InvalidTable("nonrectangular table")
                check_shape(len(self.rows) + 1, len(self.row))
                self.rows.append(tuple(self.row))
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)
        elif self.stack and self.stack[-1] == "style":
            # CSS is discarded, never forwarded.
            return
        elif data.strip():
            raise InvalidTable("unexpected text outside cells")

    def handle_startendtag(self, tag, attrs):
        raise InvalidTable("unsupported self-closing tag")

    def result(self):
        if self.stack or not self.table_seen or len(self.headers) != 1:
            raise InvalidTable("incomplete dataframe")
        check_shape(len(self.rows), len(self.headers[0]))
        return TableData(unique_columns(self.headers[0]), tuple(self.rows), "pandas-html")


def render_table(payload, mime):
    try:
        if mime == "application/vnd.dataresource+json":
            return from_json(payload)
        if not isinstance(payload, str) or len(payload) > MAX_BYTES or len(payload.encode("utf-8")) > MAX_BYTES:
            return None
        parser = PandasParser()
        parser.feed(payload)
        parser.close()
        return parser.result()
    except (InvalidTable, UnicodeError, OverflowError):
        return None
