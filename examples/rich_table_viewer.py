import marimo
app = marimo.App()

@app.cell
def _():
    from pathlib import Path
    from marimo_ipynb import read_ipynb, RenderOptions
    read_ipynb(Path(__file__).parent / "rich_tables.ipynb", options=RenderOptions(rich_tables=True, table_page_size=10))
    return

if __name__ == "__main__":
    app.run()
