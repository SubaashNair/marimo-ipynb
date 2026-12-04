import marimo

app = marimo.App()

@app.cell
def _():
    from pathlib import Path
    from marimo_ipynb import RenderOptions, PresentationOptions, read_ipynb_with_diagnostics
    result = read_ipynb_with_diagnostics(
        Path(__file__).parent / "quick_start.ipynb",
        options=RenderOptions(rich_tables=True, interactive_plotly=True,
                              presentation=PresentationOptions.preset("default")),
    )
    result.content  # noqa: B018 - marimo displays the final expression
    return

if __name__ == "__main__":
    app.run()
