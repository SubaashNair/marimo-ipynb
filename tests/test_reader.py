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
