import time

import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Locator, Page, expect

# marimo 0.26.0's mo.ui.plotly loads this script and, once it is ready, re-applies
# a fresh copy of the original figure. Legend changes made before then are reset.
# Measured in investigate/legend-rerender: runs 47233236614 and 47235520533.
MATHJAX = "https://cdn.jsdelivr.net/npm/mathjax-full@3.2.2/es5/tex-mml-svg.min.js"
MATHJAX_READY = "() => !!(window.MathJax && window.MathJax.version)"
LEGEND_ONLY = "el => el.data?.[0]?.visible === 'legendonly'"
LEGEND_SHOWN = "el => el.data?.[0] && el.data[0].visible !== 'legendonly' && el.data[0].visible !== false"


class LegendReset(AssertionError):
    """The marimo MathJax re-render discarded a legend toggle."""


def wait_state(chart: Locator, expression: str) -> None:
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        try:
            if chart.evaluate(expression):
                return
        except PlaywrightError:
            # A reactive rerender can detach the old chart; resolve the locator again.
            pass
        chart.page.wait_for_timeout(100)
    raise AssertionError("Plotly state did not change: " + expression)


def settle_after_mathjax(page: Page, timeout_ms: int = 15000) -> bool:
    """Wait for marimo's MathJax-triggered figure reset to have happened.

    Returns False if MathJax never loads (CDN blocked or offline); then the reset
    never happens either, so interacting straight away is safe.
    """
    try:
        page.wait_for_function(MATHJAX_READY, timeout=timeout_ms)
    except PlaywrightError:
        return False
    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    page.wait_for_timeout(300)
    return True


def open_chart(page, url):
    page.goto(url)
    chart = page.locator(".js-plotly-plot").first
    expect(chart).to_be_visible(timeout=60000)
    expect(chart.locator(".gtitle")).to_have_text("Saved Plotly chart")
    return chart


def test_plotly_render_and_legend(page, plotly_viewer_url):
    external = []
    page.on("request", lambda req: external.append(req.url) if "example.invalid" in req.url else None)
    chart = open_chart(page, plotly_viewer_url)
    expect(page.get_by_text("Rejected external chart resource", exact=True)).to_be_visible()
    legend = chart.locator(".legendtoggle").first
    expect(legend).to_be_visible()
    settle_after_mathjax(page)
    legend.click()
    wait_state(chart, LEGEND_ONLY)
    legend.click()
    wait_state(chart, LEGEND_SHOWN)
    assert not external


@pytest.mark.xfail(raises=LegendReset, strict=True,
                   reason="marimo 0.26.0 mo.ui.plotly re-applies the original figure when MathJax "
                          "loads, discarding earlier legend changes. XPASS means marimo fixed it: "
                          "remove this marker and the documented limitation.")
def test_legend_toggle_survives_late_mathjax(page, plotly_viewer_url):
    held = []
    page.route(MATHJAX, lambda route: held.append(route))
    chart = open_chart(page, plotly_viewer_url)
    legend = chart.locator(".legendtoggle").first
    expect(legend).to_be_visible()
    legend.click()
    wait_state(chart, LEGEND_ONLY)
    assert held, "MathJax request was not intercepted; the race is not being exercised"
    for route in held:
        route.continue_()
    if not settle_after_mathjax(page):
        pytest.skip("MathJax CDN unreachable; cannot exercise the late-load reset")
    if not chart.evaluate(LEGEND_ONLY):
        raise LegendReset("legend toggle was reset when MathJax finished loading")


def test_plotly_hover(page, plotly_viewer_url):
    chart = open_chart(page, plotly_viewer_url)
    point = chart.locator(".scatterlayer .trace .point").first
    point.scroll_into_view_if_needed()
    bounds = point.bounding_box()
    assert bounds is not None
    page.mouse.move(bounds["x"] + bounds["width"] / 2, bounds["y"] + bounds["height"] / 2)
    expect(chart.locator(".hoverlayer .hovertext").first).to_be_visible()


def test_plotly_zoom_and_pan(page, plotly_viewer_url):
    chart = open_chart(page, plotly_viewer_url)
    chart.hover()
    initial = chart.evaluate("el => el._fullLayout.xaxis.range.slice()")
    chart.locator('.modebar-btn[data-title="Zoom in"]').click()
    wait_state(chart, "el => el._fullLayout.xaxis.range[1] - el._fullLayout.xaxis.range[0] < " + str(initial[1]-initial[0]))
    zoomed = chart.evaluate("el => el._fullLayout.xaxis.range.slice()")
    chart.locator('.modebar-btn[data-title="Pan"]').click()
    drag = chart.locator(".nsewdrag").first.bounding_box()
    assert drag
    x, y = drag["x"] + drag["width"]/2, drag["y"] + drag["height"]/2
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+50,y,steps=10)
    page.mouse.up()
    wait_state(chart, "el => Math.abs(el._fullLayout.xaxis.range[0] - " + str(zoomed[0]) + ") > 0.001")
