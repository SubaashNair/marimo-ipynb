"""Report baseline metrics without machine-dependent timing assertions."""
import runpy
from pathlib import Path
from time import perf_counter
import tracemalloc

from marimo_ipynb.reader import render_html


def test_large_render_metrics(tmp_path):
    generator = Path(__file__).resolve().parents[1] / "examples" / "generate_benchmark.py"
    build = runpy.run_path(str(generator))["build"]
    build.__globals__["ROOT"] = tmp_path
    build.__globals__["ASSETS"] = tmp_path / "benchmark_assets"
    build()
    tracemalloc.start()
    try:
        start = perf_counter()
        result = render_html(tmp_path / "rendering_large.ipynb")
        elapsed = perf_counter() - start
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    print(f"100 cells: {elapsed:.3f}s; peak Python allocations {peak:,} bytes; HTML {len(result.encode('utf-8')):,} bytes")
    assert result.count("data:image/png;base64,") == 100
