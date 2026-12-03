"""Local acceptance report; never executes or uploads notebook contents."""
import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path

from marimo_ipynb import RenderOptions, PresentationOptions, read_ipynb_with_diagnostics, render_html_with_diagnostics


def digest(path):
    with path.open("rb") as stream:
        h=sha256()
        for block in iter(lambda:stream.read(65536),b""):
            h.update(block)
        return h.digest()


def inspect_notebook(path):
    before=digest(path)
    reports=[]
    for preset in ("default","teaching","compact","report"):
        options=RenderOptions(rich_tables=True,interactive_plotly=True,presentation=PresentationOptions.preset(preset))
        for name,render in (("native",read_ipynb_with_diagnostics),("static",render_html_with_diagnostics)):
            d=render(path,options=options).diagnostics
            reports.append({"preset":preset,"renderer":name,"cells":len(d.cells),"outputs":len(d.outputs),
                "statuses":dict(Counter(o.status for o in d.outputs)),
                "selected_mimes":dict(Counter(o.selected_mime or "none" for o in d.outputs)),
                "reasons":dict(Counter(c.value for o in d.outputs for c in o.reasons)),
                "seconds":d.seconds,"resources":asdict(d.resources),"cache":asdict(d.cache)})
    if digest(path)!=before:
        raise RuntimeError("Notebook bytes changed during acceptance check")
    return {"unchanged":True,"renders":reports}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("notebooks",nargs="+",type=Path)
    args=p.parse_args()
    print(json.dumps({"package":version("marimo-ipynb"),"marimo":version("marimo"),
                      "notebooks":[inspect_notebook(path) for path in args.notebooks]},indent=2))


if __name__=="__main__":
    main()
