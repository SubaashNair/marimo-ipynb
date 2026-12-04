"""Real browser gallery captures; no synthetic UI mockups."""
import os
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect
import pytest

from conftest import serve_viewer
from test_plotly import settle_after_mathjax, wait_state

CASES = [["quick_start","Quick start: saved notebook preview"],["eda","Retail sales: exploratory data analysis"],["plotly","Interactive regional sales"],["teaching","Teaching: mean and variation"],["diagnostics","Diagnostics: saved output decisions"]]


@pytest.mark.parametrize("slug,title", CASES)
def test_demo_browser(page, tmp_path_factory, slug, title):
    gallery = Path(os.environ.get("DEMO_GALLERY_DIR", "demo-gallery"))
    gallery.mkdir(parents=True, exist_ok=True)
    server = serve_viewer(tmp_path_factory, f"examples/demos/{slug}_viewer.py")
    url = next(server)
    try:
        page.set_viewport_size({"width": 1280, "height": 900})
        page.goto(url)
        expect(page.get_by_role("heading", name=title, exact=True)).to_be_visible(timeout=60000)
        if slug == "eda":
            table = page.locator("marimo-table").first
            expect(table.get_by_text("North", exact=True)).to_be_visible(timeout=15000)
            expect(table.get_by_text("South", exact=True)).to_be_visible()
            expect(table.get_by_role("columnheader", name="Revenue")).to_be_visible()
            table.get_by_text("North", exact=True).scroll_into_view_if_needed()
        if slug == "teaching":
            expect(page.get_by_role("navigation", name="Notebook contents")).to_be_visible()
        if slug == "plotly":
            chart = page.locator(".js-plotly-plot").first
            expect(chart.locator(".gtitle")).to_have_text("Revenue versus target")
            settle_after_mathjax(page)
            frames = [page.screenshot(path=str(gallery / "plotly.png"))]
            chart.locator(".legendtoggle").first.click()
            wait_state(chart, "el => el.data?.[0]?.visible === 'legendonly'")
            frames.append(page.screenshot())
            chart.locator(".legendtoggle").first.click()
            wait_state(chart, "el => el.data?.[0]?.visible !== 'legendonly' && el.data?.[0]?.visible !== false")
            frames.append(page.screenshot())
            from io import BytesIO
            images = [Image.open(BytesIO(frame)).convert("RGB") for frame in frames]
            images[0].save(gallery / "plotly-legend.gif", save_all=True,
                           append_images=images[1:], duration=1200, loop=0)
        else:
            page.screenshot(path=str(gallery / f"{slug}.png"))
    finally:
        server.close()
