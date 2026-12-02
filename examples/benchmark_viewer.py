import marimo
app = marimo.App()

@app.cell
def _():
    import marimo as mo
    from pathlib import Path
    from marimo_ipynb import read_ipynb
    return mo, Path, read_ipynb

@app.cell
def _(mo):
    fixture = mo.ui.dropdown(options=["rendering_benchmark.ipynb", "rendering_large.ipynb"], value="rendering_benchmark.ipynb", label="Fixture")
    code_visible = mo.ui.checkbox(value=True, label="Show code")
    outputs_visible = mo.ui.checkbox(value=True, label="Show outputs")
    mo.hstack([fixture, code_visible, outputs_visible])
    return fixture, code_visible, outputs_visible

@app.cell
def _(Path, fixture, code_visible, outputs_visible, read_ipynb):
    read_ipynb(Path(__file__).parent / fixture.value, show_code=code_visible.value, show_outputs=outputs_visible.value)
    return

if __name__ == "__main__":
    app.run()
