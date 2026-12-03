from playwright.sync_api import expect
import pytest


@pytest.mark.parametrize("width,scheme",[(1280,"light"),(480,"dark")])
def test_presentation(page,presentation_viewer_url,width,scheme):
    page.set_viewport_size({"width":width,"height":900})
    page.emulate_media(color_scheme=scheme)
    external = []
    page.on("request",lambda req: external.append(req.url) if "example.invalid" in req.url else None)
    page.goto(presentation_viewer_url)
    expect(page.get_by_text("Contents",exact=True)).to_be_visible(timeout=60000)
    expect(page.get_by_text("Cell 1",exact=True)).to_be_visible()
    expect(page.get_by_text("Presentation output marker",exact=True)).not_to_be_visible()
    page.get_by_text("Saved outputs",exact=True).click()
    expect(page.get_by_text("Presentation output marker",exact=True)).to_be_visible()
    page.get_by_text("Saved outputs",exact=True).click()
    expect(page.get_by_text("Presentation output marker",exact=True)).not_to_be_visible()
    link = page.get_by_role("link",name="Second section",exact=True)
    expect(link).to_be_visible()
    anchor = link.get_attribute("href")
    assert anchor.startswith("#mip-")
    expect(page.locator(anchor)).to_be_visible()
    link.click()
    assert not external
