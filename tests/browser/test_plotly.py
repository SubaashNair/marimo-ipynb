import time
from collections.abc import Callable

from playwright.sync_api import Locator, expect


def wait_state(chart: Locator, expression: str, retry: Callable[[], None] | None = None,
               retry_after: float = 3) -> None:
    """Poll until expression holds. If retry is given, re-run it every retry_after seconds.

    On a cold first session the chart can re-render just after an interaction,
    restoring the original figure and discarding the toggle (seen in CI traces).
    Re-applying the action only while the state is still unmet cannot double-toggle.
    """
    deadline = time.monotonic() + 15
    next_retry = time.monotonic() + retry_after
    while time.monotonic() < deadline:
        try:
            if chart.evaluate(expression):
                return
        except Exception:
            # A reactive rerender can detach the old chart; resolve the locator again.
            pass
        if retry and time.monotonic() >= next_retry:
            retry()
            next_retry = time.monotonic() + retry_after
        chart.page.wait_for_timeout(100)
    raise AssertionError("Plotly state did not change: " + expression)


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
    legend.click()
    wait_state(chart, "el => el.data?.[0]?.visible === 'legendonly'", retry=legend.click)
    legend.click()
    wait_state(chart, "el => el.data?.[0] && el.data[0].visible !== 'legendonly' && el.data[0].visible !== false",
               retry=legend.click)
    assert not external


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
