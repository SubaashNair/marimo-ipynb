import marimo
app = marimo.App()

@app.cell
def _():
    from marimo_ipynb import read_ipynb
    from pathlib import Path
    return read_ipynb, Path

@app.cell
def _(read_ipynb, Path):
    read_ipynb(Path(__file__).parent / 'sample.ipynb')
    return

if __name__ == '__main__':
    app.run()
