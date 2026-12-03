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
from marimo_ipynb import read_ipynb
from marimo_ipynb.reader import render_html

assert version("marimo-ipynb") == "0.3.0.dev4"
path = Path("sample.ipynb")
marker = Path("executed.txt")
nbformat.write(nbformat.v4.new_notebook(cells=[
    nbformat.v4.new_markdown_cell("# Distribution smoke test"),
    nbformat.v4.new_code_cell("open('executed.txt', 'w').write('bad')"),
]), path)
original = path.read_bytes()
assert "Distribution smoke test" in render_html(path)
assert "Distribution smoke test" in read_ipynb(path).text
assert path.read_bytes() == original
assert not marker.exists()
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
            print(f"Validated {artifact.name}")

if __name__ == "__main__":
    main()
