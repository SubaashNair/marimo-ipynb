"""Legend first-click investigation. Runs only when LEGEND_MODE is set.

Records one JSON per session: click time, MathJax load time, every change of
trace 0 visibility, and whether a diagnostic recovery click would have worked.
Pass means the FIRST click held; recovery never counts as a pass.

Modes:
  baseline       click as soon as the legend is visible (original test)
  wait-mathjax   wait until the MathJax CDN script has loaded, then click once
  block-mathjax  abort the MathJax CDN request, then click immediately
  hold-mathjax   hold the MathJax request until 1 s after the click, then release it
                 (controlled reproduction of a slow CDN)
"""
import json
import os
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

MODE = os.environ.get("LEGEND_MODE")
RECORD = os.environ.get("LEGEND_RECORD")
MATHJAX = "https://cdn.jsdelivr.net/npm/mathjax-full@3.2.2/es5/tex-mml-svg.min.js"
OBSERVE_MS = 5000

pytestmark = pytest.mark.skipif(MODE is None, reason="investigation only")

# Installed before any page script runs, so no visibility change or MathJax
# arrival is missed. Polls trace 0 visibility on whatever chart node exists.
# marimo renders plugins inside shadow roots, so search them too.
FIND_CHART = """
window.__findChart = () => {
  const walk = root => {
    const hit = root.querySelector('.js-plotly-plot');
    if (hit) return hit;
    for (const el of root.querySelectorAll('*')) {
      if (el.shadowRoot) { const r = walk(el.shadowRoot); if (r) return r; }
    }
    return null;
  };
  return walk(document);
};
"""

PROBE = FIND_CHART + """
(() => {
  const p = window.__probe = {vis: [], mathjax: null, nodes: 0};
  let last, gd = null;
  setInterval(() => {
    if (!gd || !gd.isConnected) { gd = window.__findChart(); if (gd) p.nodes++; }
    const d = gd && gd.data && gd.data[0];
    const s = d ? (d.visible === undefined ? 'true' : String(d.visible)) : 'absent';
    if (s !== last) { p.vis.push([performance.now(), s]); last = s; }
    if (p.mathjax === null && window.MathJax && window.MathJax.version) p.mathjax = performance.now();
  }, 10);
})();
"""


def visibility(page: Page) -> str:
    return page.evaluate(
        "() => { const d = window.__findChart()?.data?.[0];"
        " return d ? String(d.visible ?? 'true') : 'absent'; }")


def test_legend_first_click(page: Page, plotly_viewer_url: str) -> None:
    page.add_init_script(PROBE)
    held = []
    if MODE == "block-mathjax":
        page.route(MATHJAX, lambda route: route.abort())
    elif MODE == "hold-mathjax":
        page.route(MATHJAX, lambda route: held.append(route))
    page.goto(plotly_viewer_url)
    chart = page.locator(".js-plotly-plot").first
    expect(chart).to_be_visible(timeout=60000)
    expect(chart.locator(".gtitle")).to_have_text("Saved Plotly chart")
    legend = chart.locator(".legendtoggle").first
    expect(legend).to_be_visible()
    t_visible = page.evaluate("performance.now()")

    if MODE == "wait-mathjax":
        page.wait_for_function("() => window.__probe.mathjax !== null", timeout=30000)
        # Let marimo's isScriptLoaded effect and the resulting Plotly.react settle.
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        page.wait_for_timeout(300)

    t_click = page.evaluate("performance.now()")
    legend.click()
    if MODE == "hold-mathjax":
        page.wait_for_timeout(1000)  # toggle lands ~360 ms after the click
        assert held, "MathJax request was not intercepted"
        for route in held:
            route.continue_()
    page.wait_for_timeout(OBSERVE_MS)
    final = visibility(page)
    probe = page.evaluate("window.__probe")

    after = [s for t, s in probe["vis"] if t >= t_click]
    first_ok = final == "legendonly"
    reverted = "legendonly" in after and not first_ok

    recovered = None
    if not first_ok:  # diagnostic only; the session still fails
        legend.click()
        page.wait_for_timeout(3000)
        recovered = visibility(page) == "legendonly"

    mj = probe["mathjax"]
    record = {
        "mode": MODE,
        "first_click_ok": first_ok,
        "outcome": "first_click" if first_ok else ("reverted" if reverted else "no_toggle"),
        "recovered_by_second_click": recovered,
        "t_legend_visible_ms": round(t_visible),
        "t_click_ms": round(t_click),
        "t_mathjax_ready_ms": None if mj is None else round(mj),
        "mathjax_after_click": None if mj is None else mj > t_click,
        "chart_nodes_seen": probe["nodes"],
        "visibility_changes": [[round(t), s] for t, s in probe["vis"]],
    }
    if RECORD:
        Path(RECORD).parent.mkdir(parents=True, exist_ok=True)
        Path(RECORD).write_text(json.dumps(record, indent=1))
    assert first_ok, json.dumps(record)
