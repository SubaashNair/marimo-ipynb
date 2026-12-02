# Feature request: Read-only Jupyter notebook rendering with `mo.read_ipynb()`

## Motivation
As an educator using both Jupyter and marimo, I frequently need to display existing notebook-based teaching materials and review student submissions without converting them into executable marimo cells. Relative Markdown image references can also break when notebook content is displayed manually.

## Proposed API
```python
import marimo as mo
mo.read_ipynb('notebook.ipynb', show_code=True, show_outputs=True)
```

This would be a read-only output component, not a new execution engine or notebook file format. It would preserve cell order, render Markdown, code and supported saved outputs, resolve local images relative to the source notebook, and handle raster attachments. No notebook code would be executed or rewritten.

## Prototype
An independent proof of concept uses nbformat, markdown-it-py and bleach to produce static HTML rendered through marimo.Html. Four renderer tests pass; actual marimo integration is not yet verified. The implementation and dependency choices are provisional. Remote images, active HTML/JS, SVG and interactive widget outputs are excluded from the prototype.

## Feedback requested
Would this fit the public marimo API, or would a standalone community package be preferable? Is there an existing rendering or sanitization abstraction that should be reused? I would be interested in contributing the implementation, tests and documentation subject to maintainer feedback.
