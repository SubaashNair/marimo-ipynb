"""Isolate cache and instrumentation costs with interleaved warm measurements."""
import argparse
import base64
import cProfile
from io import BytesIO
import json
from pathlib import Path
import pstats
import statistics
import tempfile
import time
import random
import platform
from importlib.metadata import version

import nbformat
from PIL import Image
from marimo_ipynb import RenderOptions, read_ipynb, read_ipynb_with_diagnostics
from benchmark_rendering import fixture


def raster_fixture(path, kind):
    buf = BytesIO()
    if kind == "animated":
        frames = [Image.new("RGB", (256, 256), (i*13, 40, 90)) for i in range(16)]
        frames[0].save(buf, format="GIF", save_all=True, append_images=frames[1:], duration=50)
        mime = "image/gif"
    else:
        # Seeded noise exercises decoding/encoding of a genuinely large payload.
        raw = random.Random(42).randbytes(768*768*3)
        Image.frombytes("RGB", (768,768), raw).save(buf, format="PNG")
        mime = "image/png"
    encoded = base64.b64encode(buf.getvalue()).decode()
    nbformat.write(nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_code_cell("pass", outputs=[nbformat.v4.new_output("display_data", data={mime:encoded})])
        for _ in range(12)]), path)


def measure(path, repeats):
    options = {key:RenderOptions(rich_tables=True,interactive_plotly=True,cache_images=key!="cache_off")
               for key in ("cache_on","cache_off","diagnostics")}
    calls = {key:(read_ipynb_with_diagnostics if key=="diagnostics" else read_ipynb) for key in options}
    def run(key):
        return calls[key](path,options=options[key])
    for key in options:
        run(key)
    samples = {key:[] for key in options}
    keys = list(options)
    # Rotate ordering to avoid assigning systematic warmup or load to one variant.
    for i in range(repeats):
        for key in keys[i%3:]+keys[:i%3]:
            start=time.perf_counter()
            run(key)
            samples[key].append(time.perf_counter()-start)
    medians={key:statistics.median(values) for key,values in samples.items()}
    stats=run("diagnostics").diagnostics.cache
    return {"samples_seconds":samples,"median_seconds":medians,
            "cache_speedup":medians["cache_off"]/medians["cache_on"],
            "diagnostic_overhead_ratio":medians["diagnostics"]/medians["cache_on"],
            "cache_hits":stats.hits,"cache_misses":stats.misses,"cache_evictions":stats.evictions}


def profile_medium(path, output):
    for enabled in (False,True):
        options=RenderOptions(rich_tables=True,interactive_plotly=True,cache_images=enabled)
        read_ipynb(path,options=options)
        profiler=cProfile.Profile()
        profiler.runcall(read_ipynb,path,options=options)
        with output.open("a",encoding="utf-8") as stream:
            stream.write("\ncache_images="+str(enabled)+"\n")
            pstats.Stats(profiler,stream=stream).strip_dirs().sort_stats("cumulative").print_stats(35)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",required=True)
    parser.add_argument("--profile",required=True)
    parser.add_argument("--repeats",type=int,default=9)
    args=parser.parse_args()
    if args.repeats<3:
        parser.error("at least three repeats")
    report={"python":platform.python_version(),"platform":platform.platform(),
            "package":version("marimo-ipynb"),"marimo":version("marimo"),"pillow":version("Pillow"),"workloads":{}}
    profile=Path(args.profile)
    profile.write_text("",encoding="utf-8")
    with tempfile.TemporaryDirectory() as folder:
        for name in ("medium","repeated_raster","large_raster","animated"):
            path=Path(folder)/(name+".ipynb")
            if name in ("medium","repeated_raster"):
                fixture(path,100,"mixed" if name=="medium" else "image")
            else:
                raster_fixture(path,name)
            report["workloads"][name]=measure(path,args.repeats)
            if name=="medium":
                profile_medium(path,profile)
    Path(args.output).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    print(profile.read_text(encoding="utf-8"))


if __name__=="__main__":
    main()
