from urllib.parse import urlsplit
from playwright.sync_api import expect


def test_no_external_requests(page, rich_viewer_url):
    external = []
    origin = urlsplit(rich_viewer_url).netloc

    def inspect(request):
        url = urlsplit(request.url)
        if url.scheme in {"http", "https"} and url.netloc != origin:
            external.append(request.url)

    page.on("request", inspect)
    page.goto(rich_viewer_url)
    expect(page.get_by_text("Rejected structured table fixture", exact=True)).to_be_visible(timeout=60000)
    expect(page.get_by_text("HTML snapshot row", exact=True)).to_be_visible()
    assert not external
    assert page.evaluate("document.body.dataset.tableExecuted") is None
