"""Exercise native table controls against a real Marimo server."""
import re

from playwright.sync_api import expect


def open_table(page, url):
    page.goto(url)
    expect(page.get_by_text("Saved table snapshot (25 rows)", exact=True)).to_be_visible(timeout=60000)
    expect(page.get_by_text("Item-01", exact=True)).to_be_visible()
    return page.locator("marimo-table").first


def test_rich_table(page, rich_viewer_url):
    requests = []
    page.on("request", lambda req: requests.append(req.url) if "example.invalid" in req.url else None)
    page.add_init_script("window.__tableExecuted = false")
    open_table(page, rich_viewer_url)
    expect(page.get_by_text("Rejected unsafe table fixture", exact=True)).to_be_visible()
    expect(page.get_by_text("Rejected structured table fixture", exact=True)).to_be_visible()
    expect(page.get_by_text("HTML snapshot row", exact=True)).to_be_visible()
    expect(page.get_by_text("001", exact=True)).to_be_visible()
    assert page.get_by_text("Item-25", exact=True).count() == 0
    assert not requests
    assert page.evaluate("document.body.dataset.tableExecuted") is None
    assert page.locator("img[onerror]").count() == 0
    assert page.locator("a[href^='javascript:']").count() == 0


def test_table_search(page, rich_viewer_url):
    table = open_table(page, rich_viewer_url)
    search = table.get_by_placeholder(re.compile("search", re.I))
    search.fill("Item-23")
    expect(table.get_by_text("Item-23", exact=True)).to_be_visible()
    expect(table.get_by_text("Item-01", exact=True)).to_have_count(0)
    search.fill("")
    expect(table.get_by_text("Item-01", exact=True)).to_be_visible()


def test_table_pagination(page, rich_viewer_url):
    table = open_table(page, rich_viewer_url)
    next_page = table.get_by_role("button", name=re.compile("next page", re.I))
    previous = table.get_by_role("button", name=re.compile("previous page", re.I))
    next_page.click()
    expect(table.get_by_text("Item-11", exact=True)).to_be_visible()
    expect(table.get_by_text("Item-01", exact=True)).to_have_count(0)
    next_page.click()
    expect(table.get_by_text("Item-25", exact=True)).to_be_visible()
    expect(next_page).to_be_disabled()
    previous.click()
    expect(table.get_by_text("Item-11", exact=True)).to_be_visible()


def test_table_sort(page, rich_viewer_url):
    table = open_table(page, rich_viewer_url)
    header = table.get_by_role("columnheader", name=re.compile("Sales"))
    header.click()
    expect(table.get_by_text("Item-25", exact=True)).to_be_visible()
    expect(table.get_by_text("Item-01", exact=True)).to_have_count(0)
    header.click()
    expect(table.get_by_text("Item-01", exact=True)).to_be_visible()
