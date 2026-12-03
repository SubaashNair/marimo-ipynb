"""Verify wheel and sdist installation independently, outside the checkout."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import venv

ROOT = Path(__file__).resolve().parents[1]
SMOKE = """
from importlib.metadata import version
from pathlib import Path
import nbformat
from marimo_ipynb import read_ipynb, read_ipynb_with_diagnostics, render_html_with_diagnostics, RenderOptions, PresentationOptions, ResourceLimits
from marimo_ipynb.reader import render_html

assert version("marimo-ipynb") == "0.3.0rc1"
path = Path("sample.ipynb")
marker = Path("executed.txt")
nbformat.write(nbformat.v4.new_notebook(cells=[
    nbformat.v4.new_markdown_cell("# Distribution smoke test"),
    nbformat.v4.new_code_cell("open('executed.txt', 'w').write('bad')"),
]), path)
original = path.read_bytes()
assert "Distribution smoke test" in render_html(path)
assert "Distribution smoke test" in read_ipynb(path).text
options = RenderOptions(presentation=PresentationOptions.preset("teaching"), limits=ResourceLimits())
assert "Distribution smoke test" in read_ipynb_with_diagnostics(path, options=options).content.text
assert render_html_with_diagnostics(path, options=options).diagnostics.resources.notebook_bytes == len(original)
assert path.read_bytes() == original
assert not marker.exists()
"""

RICH_SMOKE = """
from pathlib import Path
import nbformat
from marimo_ipynb import read_ipynb_with_diagnostics, RenderOptions
from plotly.graph_objects import Figure
path = Path("rich.ipynb")
nbformat.write(nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell("raise RuntimeError('must not execute')", outputs=[
    nbformat.v4.new_output("display_data",data={"application/vnd.plotly.v1+json":{"data":[{"type":"scatter","x":[1,2],"y":[3,4]}]}}),
    nbformat.v4.new_output("display_data",data={"application/vnd.dataresource+json":{"schema":{"fields":[{"name":"sales"}]},"data":[{"sales":4}]}})
])]),path)
result=read_ipynb_with_diagnostics(path,options=RenderOptions(rich_tables=True,interactive_plotly=True))
assert [o.selected_mime for o in result.diagnostics.outputs]==["application/vnd.plotly.v1+json","application/vnd.dataresource+json"]
assert "marimo-plotly" in result.content.text
assert "marimo-table" in result.content.text
"""

def main():
    dist = ROOT / "dist"
    wheels = sorted(dist.glob("*.whl"))
    sdists = sorted(dist.glob("*.tar.gz"))
    if len(wheels) != 1 or len(sdists) != 1:
        raise SystemExit("Expected exactly one wheel and one sdist in dist/. Remove old build artifacts first.")
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    for artifact in wheels + sdists:
        with tempfile.TemporaryDirectory(prefix="marimo-ipynb-dist-") as tmp:
            root = Path(tmp)
            venv.EnvBuilder(with_pip=True).create(root / "venv")
            python = root / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            subprocess.run([str(python), "-m", "pip", "install", str(artifact)], cwd=root, env=env, check=True)
            subprocess.run([str(python), "-m", "pip", "check"], cwd=root, env=env, check=True)
            subprocess.run([str(python), "-I", "-c", SMOKE], cwd=root, env=env, check=True)
            subprocess.run([str(python), "-m", "pip", "install", str(artifact) + "[plotly]"], cwd=root, env=env, check=True)
            subprocess.run([str(python), "-m", "pip", "check"], cwd=root, env=env, check=True)
            subprocess.run([str(python), "-I", "-c", RICH_SMOKE], cwd=root, env=env, check=True)
            print(f"Validated {artifact.name} (base and plotly extra)")

if __name__ == "__main__":
    main()
