import base64
import importlib.util
from pathlib import Path
import nbformat as n
import pytest
from marimo_ipynb.reader import render_html, read_ipynb

PNG = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII='

def sample(root, cells):
    path = root / 'test.ipynb'
    n.write(n.v4.new_notebook(cells=cells), path)
    return path

def test_local_attachment_and_order(tmp_path):
    (tmp_path / 'image.png').write_bytes(base64.b64decode(PNG))
    path = sample(tmp_path, [n.v4.new_markdown_cell('# First\n![Screenshot](image.png)\n![Attached](attachment:pic.png)', attachments={'pic.png': {'image/png': PNG}}), n.v4.new_code_cell('x = 1'), n.v4.new_markdown_cell('Last')])
    original = path.read_bytes()
    result = render_html(path)
    assert result.count('data:image/png;base64,') == 2
    assert result.index('First') < result.index('x = 1') < result.index('Last')
    assert path.read_bytes() == original

def test_outputs_and_visibility(tmp_path):
    path = sample(tmp_path, [n.v4.new_code_cell('dangerous_call()', outputs=[n.v4.new_output('stream', name='stdout', text='hello'), n.v4.new_output('display_data', data={'image/png': PNG}), n.v4.new_output('display_data', data={'text/html': '<script>bad()</script>'})])])
    result = render_html(path)
    assert 'hello' in result and 'data:image/png' in result and 'bad()' not in result
    result = render_html(path, show_code=False, show_outputs=False)
    assert 'dangerous_call' not in result and 'hello' not in result

def test_unsafe_images_and_html(tmp_path):
    root = tmp_path / 'nested'; root.mkdir()
    (tmp_path / 'secret.png').write_bytes(base64.b64decode(PNG))
    (root / 'link.png').symlink_to(tmp_path / 'secret.png')
    path = sample(root, [n.v4.new_markdown_cell('![a](../secret.png) ![b](link.png) ![c](https://example.com/p.png)\n<script>alert(1)</script>')])
    result = render_html(path)
    assert result.count('Image unavailable') == 3 and '<script>' not in result and 'data:image/png' not in result

def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        render_html(tmp_path / 'missing.ipynb')

@pytest.mark.skipif(importlib.util.find_spec('marimo') is None, reason='marimo not installed')
def test_marimo_smoke(tmp_path):
    path = sample(tmp_path, [n.v4.new_markdown_cell('# Hello')])
    assert 'Hello' in read_ipynb(path).text


def test_markdown_structure(tmp_path):
    path = sample(tmp_path, [n.v4.new_markdown_cell(
        '# Title\n\n## Section\n\n3. Parent\n   - Nested\n\n**Bold** and *italic*\n\n| A | B |\n| --- | --- |\n| 1 | 2 |'
    )])
    result = render_html(path)
    for tag in ('<h1>', '<h2>', '<ol start="3">', '<ul>', '<strong>', '<em>', '<table>'):
        assert tag in result


def test_native_dispatch(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace
    path = sample(tmp_path, [
        n.v4.new_markdown_cell('# Heading\n\n![Local](image.png)'),
        n.v4.new_code_cell('print("hello")', outputs=[n.v4.new_output('stream', name='stdout', text='hello')]),
    ])
    (tmp_path / 'image.png').write_bytes(base64.b64decode(PNG))
    monkeypatch.setitem(sys.modules, 'marimo', SimpleNamespace(
        md=lambda source: ('markdown', source),
        vstack=lambda parts, gap: parts,
    ))
    parts = read_ipynb(path)
    assert len(parts) == 3
    assert '<h1>Heading</h1>' in parts[0][1]
    assert 'data:image/png;base64,' in parts[0][1]
    assert parts[1][1].startswith('\x60\x60\x60python\n')
    assert '<pre><code>hello</code></pre>' in parts[2][1]
    assert 'Saved stdout' in parts[2][1]
    assert len(read_ipynb(path, show_code=False, show_outputs=False)) == 1


def test_code_fence_cannot_break_out():
    from marimo_ipynb.reader import _code_fence
    source = 'x = 1\n' + '\x60' * 5 + '\n<script>bad()</script>'
    fenced = _code_fence(source, 'python')
    assert fenced.startswith('\x60' * 6 + 'python\n')
    assert fenced.endswith('\x60' * 6)
    assert source in fenced


def test_native_math_and_fences(tmp_path):
    from marimo_ipynb.reader import _native_parts
    source = "Inline $E=mc^2$.\n\n$$\\frac{1}{n}\\sum_{i=1}^{n}x_i$$\n\n" + "\x60"*3 + "sql\nSELECT 1;\n" + "\x60"*3
    parts = _native_parts(source, tmp_path, {})
    assert "Inline $E=mc^2$." in parts
    assert any(p.startswith("$$\\frac") for p in parts)
    assert any(p.startswith("\x60"*3 + "sql\n") for p in parts)

def test_math_and_markup_safety(tmp_path):
    from marimo_ipynb.reader import _native_parts, _safe_math
    assert not _safe_math(r"\href{https://example.com}{x}")
    assert not _safe_math(r"\htmlClass{foo}{x}")
    assert not _safe_math(r"\def\x{a}")
    source = '<script>alert(1)</script>\n\n![Remote](https://example.invalid/x.png)\n\n$$\\href{https://example.com}{x}$$'
    parts = _native_parts(source, tmp_path, {})
    joined = "\n".join(parts)
    assert '<script>' not in joined
    assert '<img' not in joined
    assert 'Image unavailable' in joined
    assert not any(p.startswith("$$") for p in parts)

def test_strike_and_table_alignment(tmp_path):
    path = sample(tmp_path, [n.v4.new_markdown_cell("~~old~~\n\n| A | B |\n| --- | ---: |\n| x | 1 |")])
    result = render_html(path)
    assert '<s>old</s>' in result
    assert 'text-align:right' in result.replace(' ', '')

def test_saved_error_label(tmp_path):
    path = sample(tmp_path, [n.v4.new_code_cell("raise ValueError()", outputs=[n.v4.new_output("error", ename="ValueError", evalue="example", traceback=["ValueError: example"])])])
    assert "Saved exception" in render_html(path)
