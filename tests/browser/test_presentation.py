import re
from urllib.parse import urlsplit
from playwright.sync_api import expect
import pytest


@pytest.mark.parametrize("width,scheme",[(1280,"light"),(480,"dark")])
def test_presentation(page,presentation_viewer_url,width,scheme):
    page.set_viewport_size({"width":width,"height":900})
    page.emulate_media(color_scheme=scheme)
    external = []
    origin = urlsplit(presentation_viewer_url).netloc
    def inspect(req):
        url = urlsplit(req.url)
        if url.scheme in {"http","https"} and url.netloc != origin:
            external.append(req.url)
    page.on("request",inspect)
    page.goto(presentation_viewer_url)
    expect(page.get_by_text("Contents",exact=True)).to_be_visible(timeout=60000)
    expect(page.get_by_text("Cell 1",exact=True)).to_be_visible()
    code_button = page.get_by_role("button",name="Code",exact=True)
    code_region = page.get_by_role("region",name="Code",exact=True)
    expect(code_region).not_to_be_visible()
    code_button.click()
    expect(code_region.get_by_text("# Presentation code marker",exact=True)).to_be_visible()
    code_button.click()
    expect(code_region).not_to_be_visible()
    output_button = page.get_by_role("button",name="Saved outputs",exact=True)
    output_region = page.get_by_role("region",name="Saved outputs",exact=True)
    expect(output_region).not_to_be_visible()
    output_button.click()
    expect(output_region.get_by_text("Presentation output marker",exact=True)).to_be_visible()
    table = output_region.locator("marimo-table")
    expect(table.get_by_text("QA-01",exact=True)).to_be_visible()
    search = table.get_by_placeholder(re.compile("search",re.I))
    search.fill("QA-12")
    expect(table.get_by_text("QA-12",exact=True)).to_be_visible()
    search.fill("")
    expect(table.get_by_text("QA-01",exact=True)).to_be_visible()
    chart = output_region.locator(".js-plotly-plot")
    expect(chart.locator(".gtitle")).to_have_text("Collapsed Plotly chart")
    from test_plotly import settle_after_mathjax, wait_state
    settle_after_mathjax(page)
    chart.locator(".legendtoggle").first.click()
    wait_state(chart,"el => el.data?.[0]?.visible === 'legendonly'")
    output_button.click()
    expect(output_region).not_to_be_visible()
    output_button.click()
    expect(output_region.get_by_text("Presentation output marker",exact=True)).to_be_visible()
    output_button.click()
    image = page.get_by_alt_text("Local snapshot",exact=True)
    expect(image).to_be_visible()
    dimensions = image.evaluate("""el => {
        const s = getComputedStyle(el), r = el.getBoundingClientRect();
        return {width:r.width,parent:el.parentElement.clientWidth, left:parseFloat(s.marginLeft),
                right:parseFloat(s.marginRight),max:s.maxWidth, natural:el.naturalWidth};
    }""")
    assert dimensions["natural"] > 0
    assert abs(dimensions["width"] / dimensions["parent"] - 0.75) < 0.04, dimensions
    assert abs(dimensions["left"]-dimensions["right"]) < 2, dimensions
    assert dimensions["max"] == "100%"
    link = page.get_by_role("navigation",name="Notebook contents").get_by_role("link",name="Second section",exact=True)
    anchor = link.get_attribute("href")
    assert anchor.startswith("#mip-")
    target = page.locator(anchor)
    expect(target).not_to_be_in_viewport()
    link.click()
    expect(target).to_be_in_viewport(timeout=10000)
    # Native math may load the host frontend's pinned MathJax asset.
    # Never permit arbitrary CDN paths or notebook-selected resources.
    allowed_host_assets = {"https://cdn.jsdelivr.net/npm/mathjax-full@3.2.2/es5/tex-mml-svg.min.js"}
    assert set(external) <= allowed_host_assets, external
