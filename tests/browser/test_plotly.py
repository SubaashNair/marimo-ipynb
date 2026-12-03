from playwright.sync_api import expect


def test_plotly_render_and_legend(page, plotly_viewer_url):
    external = []
    page.on("request", lambda req: external.append(req.url) if "example.invalid" in req.url else None)
    page.goto(plotly_viewer_url)
    chart = page.locator(".js-plotly-plot").first
    expect(chart).to_be_visible(timeout=60000)
    expect(chart.locator(".gtitle")).to_have_text("Saved Plotly chart")
    expect(page.get_by_text("Rejected external chart resource", exact=True)).to_be_visible()
    legend = chart.locator(".legendtoggle").first
    expect(legend).to_be_visible()
    legend.click()
    page.wait_for_function("document.querySelector('.js-plotly-plot').data[0].visible === 'legendonly'")
    legend.click()
    page.wait_for_function("document.querySelector('.js-plotly-plot').data[0].visible === true")
    assert not external
