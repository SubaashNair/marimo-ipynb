"""Real browser checks. No notebook code is intentionally executed."""
import pytest

pytest.importorskip("pytest_playwright")
from playwright.sync_api import expect


@pytest.mark.parametrize("width,scheme", [(1280, "light"), (480, "dark")])
def test_rendering(page, viewer_url, width, scheme):
    page.set_viewport_size({"width": width, "height": 900})
    page.emulate_media(color_scheme=scheme)
    external = []
    page.on("request", lambda req: external.append(req.url)
            if "example.invalid" in req.url else None)
    page.goto(viewer_url)
    end = page.get_by_role("heading", name="End of benchmark", exact=True)
    expect(end).to_be_visible(timeout=60000)
    expect(page.get_by_role("heading", name="Rendering benchmark", exact=True)).to_be_visible()
    for level in range(1, 7):
        expect(page.get_by_role("heading", name=f"H{level}", exact=True)).to_be_visible()
    expect(page.get_by_text("Saved stdout", exact=True)).to_be_visible()
    expect(page.get_by_text("Saved exception", exact=True)).to_be_visible()
    expect(page.get_by_text("Plotly figure fallback", exact=True)).to_be_visible()
    expect(page.locator("ol[start='3']").first).to_be_attached()
    expect(page.locator("table").filter(has_text="GPU").first).to_be_visible()
    for alt in ("PNG", "JPEG", "GIF", "WebP", "Embedded", "Saved cell output"):
        img = page.get_by_role("img", name=alt, exact=True)
        expect(img).to_have_count(1)
        img.scroll_into_view_if_needed()
        expect(img).to_be_visible()
        assert img.evaluate("(el) => el.complete && el.naturalWidth === 640 && el.naturalHeight === 240")
    assert not external
    assert page.evaluate("document.body.dataset.benchmarkExecuted") is None
    assert page.locator("img[onerror]").count() == 0
    assert page.locator("a[href^='javascript:']").count() == 0
    # OS color preference is emulated; explicit marimo theme switching is not asserted.
    page.screenshot(path=f"test-results/benchmark-{scheme}.png", full_page=True)
