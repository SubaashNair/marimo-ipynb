import marimo
app = marimo.App()

@app.cell
def _():
    from pathlib import Path
    from marimo_ipynb import read_ipynb, RenderOptions
    read_ipynb(Path(__file__).parent / "plotly_outputs.ipynb", options=RenderOptions(interactive_plotly=True))
    return

if __name__ == "__main__":
    app.run()
