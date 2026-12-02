"""Generate deterministic, synthetic compatibility fixtures without executing notebooks."""
from pathlib import Path
import base64
import nbformat as n
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "benchmark_assets"

def build():
    ASSETS.mkdir(exist_ok=True)
    img = Image.new("RGB", (640, 240), "#e5efff")
    draw = ImageDraw.Draw(img)
    draw.rectangle((30, 30, 610, 210), outline="#224477", width=4)
    for i, height in enumerate([60, 100, 140, 90]):
        x = 70 + i * 130
        draw.rectangle((x, 190-height, x+80, 190), fill="#336699")
    draw.text((45, 12), "Synthetic chart - 640 x 240", fill="#112233")
    for name, fmt in [("chart.png", "PNG"), ("chart.jpg", "JPEG"), ("chart.gif", "GIF"), ("chart.webp", "WEBP")]:
        img.save(ASSETS / name, format=fmt)
    png = base64.b64encode((ASSETS / "chart.png").read_bytes()).decode()
    cells = []
    def md(source, **kwargs):
        cells.append(n.v4.new_markdown_cell(source, **kwargs))
    def code(source, outputs=None):
        cells.append(n.v4.new_code_cell(source, outputs=outputs or []))
    def output(data):
        return n.v4.new_output("display_data", data=data)
    md("# Rendering benchmark\nSynthetic fixtures only. This notebook must never be executed by the viewer.")
    md("# H1\n## H2\n### H3\n#### H4\n##### H5\n###### H6\n\nFirst paragraph.\n\nSecond paragraph with **bold**, *italic*, ~~strike~~ and " + chr(96) + "inline code" + chr(96) + ".\n\n> Block quote\n\n---")
    md("## Lists\n\n3. First numbered item\n   - Nested bullet\n     - Deeper bullet\n4. Second numbered item\n\n- One\n- Two\n\n## Table\n\n| Item | Price |\n| --- | ---: |\n| GPU | 300 |\n| CPU | 200 |")
    md("## Mathematics (exploratory)\n\nInline $E=mc^2$.\n\n$$\\frac{1}{n}\\sum_{i=1}^{n}x_i$$")
    md("## Local images\n\nBefore PNG.\n\n![PNG](benchmark_assets/chart.png)\n\nAfter PNG.\n\n![JPEG](benchmark_assets/chart.jpg)\n\n![GIF](benchmark_assets/chart.gif)\n\n![WebP](benchmark_assets/chart.webp)")
    md("## Attachment\n\n![Embedded](attachment:chart.png)", attachments={"chart.png": {"image/png": png}})
    code("import pandas as pd\nvalues = [1, 2, 3]\nprint(sum(values))", [n.v4.new_output("stream", name="stdout", text="6\n")])
    md("## Markdown code fences\n\n" + chr(96)*3 + "sql\nSELECT * FROM products;\n" + chr(96)*3 + "\n\n" + chr(96)*3 + "bash\nprintf hello\n" + chr(96)*3)
    code("raise ValueError('example')", [n.v4.new_output("error", ename="ValueError", evalue="example", traceback=["ValueError: example"])])
    code("# Saved raster chart (synthetic, not actual matplotlib execution)", [output({"image/png": png, "text/plain": "<Figure>"})])
    code("# Saved dataframe MIME bundle", [output({"text/plain": "  item  price\n0  GPU    300", "text/html": "<table><tr><td>GPU</td><td>300</td></tr></table>"})])
    code("# Plotly MIME bundle (unsupported interactive output)", [output({"application/vnd.plotly.v1+json": {"data": [{"type": "bar", "x": ["A"], "y": [1]}], "layout": {}}, "text/plain": "Plotly figure fallback"})])
    md("## Security fixtures\n\n![Traversal](../outside.png)\n\n![Remote](https://example.invalid/image.png)\n\n<script>document.body.dataset.benchmarkExecuted='yes'</script>\n\n<img src=x onerror=alert(1)>\n\n[Unsafe link](javascript:alert(1))")
    code("# HTML-only output must not execute", [output({"text/html": "<script>document.body.dataset.benchmarkExecuted='yes'</script>"})])
    cells.append(n.v4.new_raw_cell("Raw text <b>not markup</b>"))
    md("## End of benchmark")
    for i, cell in enumerate(cells):
        cell.id = f"bench-{i:03d}"
    notebook = n.v4.new_notebook(cells=cells, metadata={"language_info": {"name": "python"}})
    n.validate(notebook)
    n.write(notebook, ROOT / "rendering_benchmark.ipynb")
    large = [n.v4.new_markdown_cell(f"## Section {i}\n\nSynthetic paragraph **bold**.\n\n![Chart](benchmark_assets/chart.png)", id=f"large-{i:03d}") for i in range(100)]
    n.write(n.v4.new_notebook(cells=large), ROOT / "rendering_large.ipynb")

if __name__ == "__main__":
    build()
