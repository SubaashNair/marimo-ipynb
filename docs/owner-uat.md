# Owner acceptance testing

Use trusted local teaching notebooks with saved outputs: EDA/Pandas, visualization (Matplotlib raster and Plotly), and machine learning or NLP (metrics, equations, saved exceptions if present). No need to upload notebooks or datasets.

From the feature checkout, activate the existing environment, install editable with the Plotly extra, then run:

```bash
python scripts/check_real_notebooks.py "/path/to/eda.ipynb" "/path/to/visualization.ipynb" "/path/to/ml.ipynb" > owner-uat.json
```

The report contains counts, selected supported MIME names, coarse reasons, timing, resources and cache statistics, and verifies unchanged notebook bytes across all four presets and both renderers. It excludes paths and notebook contents. Errors propagate; review any traceback locally before sharing. This is a rendering smoke test, not proof of browser behavior.

For visual acceptance, launch Marimo and in one cell import read_ipynb_with_diagnostics, RenderOptions, PresentationOptions; in another cell assign result = read_ipynb_with_diagnostics("your notebook path", options=RenderOptions(rich_tables=True, interactive_plotly=True, presentation=PresentationOptions.preset("teaching"))); display result.content in a third cell and result.diagnostics.to_records() in a fourth.

Check headings, images, code accordion, table search/sort/pagination (where enough rows), chart legend hide/show, hover and zoom, expected saved outputs and safe fallback. Test default layout and hidden code/outputs. Compare with original saved notebook, not a rerun of its code. Report pass/fail/not applicable and any unexpected fallback. Do not share confidential contents. Owner sign-off remains manual.

Browser reliability: CI runs ten independent pytest invocations on fresh Marimo servers and browser sessions. Each runs the legend test, which waits for marimo's MathJax load before a single click, and the controlled race test, which holds MathJax until after the click and is a strict expected failure while marimo resets the legend. No interaction or pytest retries; any failure (including an unexpected pass) fails the job. Ten successes are evidence, not proof of zero intermittent failures. When checking legend hide/show manually, wait for the chart to finish loading; an early click can be reset by marimo (see README known limitation).
