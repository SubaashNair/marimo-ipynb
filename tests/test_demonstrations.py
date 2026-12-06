"""Synthetic demonstration regression: no execution or source modification."""
from pathlib import Path

import nbformat
import pytest
from marimo_ipynb import RenderOptions, PresentationOptions, read_ipynb_with_diagnostics, render_html_with_diagnostics

ROOT = Path(__file__).resolve().parents[1] / "examples" / "demos"
CASES = [["quick_start","Quick start: saved notebook preview","default"],["eda","Retail sales: exploratory data analysis","report"],["plotly","Interactive regional sales","default"],["teaching","Teaching: mean and variation","teaching"],["diagnostics","Diagnostics: saved output decisions","default"]]


@pytest.mark.parametrize("slug,title,preset", CASES)
def test_demo(slug, title, preset):
    path = ROOT / (slug + ".ipynb")
    original = path.read_bytes()
    nbformat.validate(nbformat.read(path, as_version=4))
    options = RenderOptions(rich_tables=True, interactive_plotly=True,
                            presentation=PresentationOptions.preset(preset))
    native = read_ipynb_with_diagnostics(path, options=options)
    static = render_html_with_diagnostics(path, options=options)
    assert title in native.content.text and title in static.content
    assert native.diagnostics.outputs
    if slug == "eda":
        assert "marimo-table" in native.content.text
    if slug == "plotly":
        assert "marimo-plotly" in native.content.text
    assert path.read_bytes() == original
