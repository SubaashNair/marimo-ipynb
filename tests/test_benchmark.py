import runpy
from pathlib import Path

import nbformat
import pytest

from marimo_ipynb.reader import render_html

@pytest.fixture
def benchmark(tmp_path):
    generator = Path(__file__).resolve().parents[1] / "examples" / "generate_benchmark.py"
    namespace = runpy.run_path(str(generator))
    build = namespace["build"]
    build.__globals__["ROOT"] = tmp_path
    build.__globals__["ASSETS"] = tmp_path / "benchmark_assets"
    build()
    return tmp_path

def test_benchmark_fixtures(benchmark):
    path = benchmark / "rendering_benchmark.ipynb"
    original = path.read_bytes()
    nbformat.validate(nbformat.read(path, as_version=4))
    result = render_html(path)
    for mime in ("png", "jpeg", "gif", "webp"):
        assert f"data:image/{mime};base64," in result
    assert result.count("data:image/png;base64,") >= 3
    assert result.index("Before PNG") < result.index("After PNG")
    assert "<ol start=\"3\">" in result
    assert "Plotly figure fallback" in result
    assert "Image unavailable" in result
    assert "<script>" not in result
    assert path.read_bytes() == original

def test_large_fixture(benchmark):
    path = benchmark / "rendering_large.ipynb"
    assert len(nbformat.read(path, as_version=4).cells) == 100
    result = render_html(path)
    assert result.count("data:image/png;base64,") == 100
    assert "Section 99" in result
