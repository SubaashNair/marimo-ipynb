# marimo-ipynb (prototype)

Read-only previews of existing Jupyter notebooks inside marimo. No conversion, no execution, no source modifications.

```bash
python -m pip install -e '.[test]'
marimo edit examples/viewer.py
```

```python
from marimo_ipynb import read_ipynb
read_ipynb('Project/Newegg Webscraping Project.ipynb')
```

Paths are relative to the Python working directory; images are resolved relative to the Jupyter notebook. Optional `show_code=False` and `show_outputs=False` hide those sections. The package supports Markdown, local PNG/JPEG/GIF/WebP references, raster attachments, saved raster plots and plain-text outputs. The v0.2 development renderer uses native marimo Markdown and vertical layout, with fenced code blocks for syntax highlighting. Browser fidelity still requires acceptance testing. Raw HTML is disabled; remote images, SVG, interactive widgets and HTML-only outputs are unsupported. Local images are limited to the notebook directory (including symlink resolution) and 10 MiB per image. Use only notebooks and folders you trust; links can still lead to external sites. Not a full sandbox. Math, rich HTML tables, interactive plots and dark/light theme fidelity are not yet validated.

Run `python -m pytest -q`. A real marimo installation is required for the integration smoke test and browser preview. Package name and upstream API are provisional; no monkey patching.
