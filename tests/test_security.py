import nbformat as n
from marimo_ipynb.reader import read_ipynb, render_html, _safe_math


def test_no_execution_and_no_mutation(tmp_path):
    marker = tmp_path / "executed.txt"
    path = tmp_path / "test.ipynb"
    n.write(n.v4.new_notebook(cells=[n.v4.new_code_cell(
        f"open({str(marker)!r}, 'w').write('executed')"
    )]), path)
    before = path.read_bytes()
    render_html(path)
    read_ipynb(path)
    assert not marker.exists()
    assert path.read_bytes() == before


def test_active_html_and_external_images(tmp_path):
    path = tmp_path / "test.ipynb"
    n.write(n.v4.new_notebook(cells=[n.v4.new_markdown_cell(
        '<img src=x onerror=alert(1)>\n\n![Remote](https://example.invalid/p.png)\n\n'
        '[Bad](javascript:alert(1))\n\n<iframe src="https://example.invalid"></iframe>'
    )]), path)
    result = render_html(path)
    assert '<iframe' not in result
    assert '<img' not in result
    assert 'href="javascript:' not in result
    assert 'Image unavailable' in result


def test_restricted_tex():
    for expression in (r"\href{https://example.invalid}{x}", r"\def\x{a}", r"\htmlClass{a}{b}"):
        assert not _safe_math(expression)
