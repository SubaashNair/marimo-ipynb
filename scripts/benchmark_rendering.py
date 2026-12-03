"""Deterministic local benchmark; no external datasets, no notebook execution."""
import argparse
import base64
from io import BytesIO
import json
from pathlib import Path
import platform
import statistics
import tempfile
import time
import tracemalloc
from importlib.metadata import version

import nbformat
from PIL import Image
from marimo_ipynb import RenderOptions, read_ipynb


def fixture(path, count, workload):
    buffer = BytesIO()
    Image.new("RGB", (256, 256), "navy").save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode()
    cells = []
    for i in range(count):
        if workload == "plain":
            cells.append(nbformat.v4.new_markdown_cell("# Section " + str(i) + "\n\nDeterministic benchmark text."))
        else:
            data = {"image/png": encoded, "text/plain": "saved raster"}
            if workload == "mixed" and i % 3 == 1:
                data = {"application/vnd.dataresource+json": {"schema": {"fields": [{"name": "x"}]}, "data": [{"x": j} for j in range(50)]}, "text/plain": "table"}
            elif workload == "mixed" and i % 3 == 2:
                data = {"application/vnd.plotly.v1+json": {"data": [{"type": "scatter", "x": list(range(50)), "y": list(range(50))}]}, "text/plain": "chart"}
            cells.append(nbformat.v4.new_code_cell("pass", outputs=[nbformat.v4.new_output("display_data", data=data)]))
    nbformat.write(nbformat.v4.new_notebook(cells=cells), path)


def measure(path, repeats):
    options = RenderOptions(rich_tables=True, interactive_plotly=True)
    read_ipynb(path, options=options)
    timings = []
    for _ in range(repeats):
        start = time.perf_counter()
        read_ipynb(path, options=options)
        timings.append(time.perf_counter() - start)
    tracemalloc.start()
    try:
        read_ipynb(path, options=options)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return {"median_seconds": statistics.median(timings), "samples_seconds": timings,
            "max_seconds": max(timings), "peak_python_bytes": peak, "notebook_bytes": path.stat().st_size}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    if args.repeats < 2:
        parser.error("at least two repeats")
    report = {"python": platform.python_version(), "platform": platform.platform(),
              "package": version("marimo-ipynb"), "marimo": version("marimo"), "pillow": version("Pillow"), "workloads": {}}
    with tempfile.TemporaryDirectory() as folder:
        for name, count, kind in [("small",10,"plain"),("medium",100,"mixed"),("large",1000,"plain"),("repeated_raster",100,"image")]:
            path = Path(folder) / (name + ".ipynb")
            fixture(path,count,kind)
            report["workloads"][name] = measure(path,args.repeats)
    Path(args.output).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    main()
