import marimo
app = marimo.App()

@app.cell
def _():
    from pathlib import Path
    from marimo_ipynb import read_ipynb, RenderOptions, PresentationOptions
    read_ipynb(Path(__file__).parent / "presentation.ipynb",
               options=RenderOptions(rich_tables=True, interactive_plotly=True, table_page_size=5, presentation=PresentationOptions(image_width="75%", image_alignment="center", collapse_code=True, collapse_outputs=True, show_toc=True, show_cell_numbers=True, enhanced_math=True)))
    return

if __name__ == "__main__":
    app.run()
