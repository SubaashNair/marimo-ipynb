from playwright.sync_api import expect


def test_rich_table(page, rich_viewer_url):
    requests = []
    page.on("request", lambda req: requests.append(req.url) if "example.invalid" in req.url else None)
    page.goto(rich_viewer_url)
    expect(page.get_by_text("Saved table snapshot (25 rows)", exact=True)).to_be_visible(timeout=60000)
    expect(page.get_by_text("Item-01", exact=True)).to_be_visible()
    expect(page.get_by_text("Rejected unsafe table fixture", exact=True)).to_be_visible()
    assert page.get_by_text("Item-25", exact=True).count() == 0
    assert not requests
    assert page.evaluate("document.body.dataset.tableExecuted") is None
    assert page.locator("img[onerror]").count() == 0
