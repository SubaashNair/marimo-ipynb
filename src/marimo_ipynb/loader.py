"""Shared local notebook loading boundary."""
from pathlib import Path
import nbformat


def load_notebook(path):
    path = Path(path).resolve(strict=True)
    if path.suffix.lower() != '.ipynb':
        raise ValueError('Expected an .ipynb file')
    return path, nbformat.read(path, as_version=4)
