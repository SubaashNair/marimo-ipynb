# Demonstration gallery

All examples use fictional data and saved outputs. No original notebook execution is required. Install the Plotly extra and launch from the repository root. Each viewer is independently runnable.

| Demo | Notebook | Viewer |
|---|---|---|
| Quick start: saved notebook preview | [Notebook](../examples/demos/quick_start.ipynb) | [Viewer](../examples/demos/quick_start_viewer.py) |
| Retail sales: exploratory data analysis | [Notebook](../examples/demos/eda.ipynb) | [Viewer](../examples/demos/eda_viewer.py) |
| Interactive regional sales | [Notebook](../examples/demos/plotly.ipynb) | [Viewer](../examples/demos/plotly_viewer.py) |
| Teaching: mean and variation | [Notebook](../examples/demos/teaching.ipynb) | [Viewer](../examples/demos/teaching_viewer.py) |
| Diagnostics: saved output decisions | [Notebook](../examples/demos/diagnostics.ipynb) | [Viewer](../examples/demos/diagnostics_viewer.py) |

Run `python -m marimo edit examples/demos/quick_start_viewer.py` (substitute any viewer above). For real browser captures run `python -m pytest tests/browser/test_demonstrations.py -v --browser chromium` after installing test/qa extras and Chromium. CI uploads the `demonstration-gallery` artifact containing screenshots and an animated Plotly legend sequence. Actual captures must be reviewed before embedding in public README; no mock or unverified image is presented as a screenshot. The GIF is a sequence of verified chart states, not a screen recording.

## Verified candidate captures

Workflow [47303428291](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291) passed all five demonstration browser cases. [Download the five actual screenshots and three-frame GIF](https://github.com/SubaashNair/marimo-ipynb/actions/runs/47303428291/artifacts/15826326166) while the private artifact remains available. Technical visual review accepted; teaching/diagnostic captures are partial and final GIF frame has a transient tooltip. Artifacts may expire and require repository access; no permanent public image links or embedded binaries are claimed. Regenerate using the command above.
