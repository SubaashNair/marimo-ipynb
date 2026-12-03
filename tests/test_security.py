import json
import base64
import nbformat
import pytest
from marimo_ipynb import RenderOptions, ResourceLimits, ResourceLimitError, read_ipynb
from marimo_ipynb.reader import render_html
from marimo_ipynb.loader import load_notebook, check_depth
from marimo_ipynb.renderers.image import _resolve
from marimo_ipynb.renderers.markdown import _markdown, _allowed_attribute
from marimo_ipynb.registry import render_bundle


def notebook(tmp_path, cells):
    path = tmp_path / "test.ipynb"
    nbformat.write(nbformat.v4.new_notebook(cells=cells), path)
    return path


@pytest.mark.parametrize("kwargs", [{"notebook_bytes":0},{"max_cells":True},{"json_depth":129},{"aggregate_bytes":-1}])
def test_invalid_limits(kwargs):
    with pytest.raises(ValueError):
        ResourceLimits(**kwargs)


def test_invalid_options():
    with pytest.raises(ValueError):
        RenderOptions(limits={})


@pytest.mark.parametrize("renderer", [render_html, read_ipynb])
def test_file_limit(tmp_path, renderer):
    path = notebook(tmp_path, [nbformat.v4.new_markdown_cell("abc")])
    with pytest.raises(ResourceLimitError, match="file size"):
        renderer(path, options=RenderOptions(limits=ResourceLimits(notebook_bytes=10)))


def test_structural_limits(tmp_path):
    output = nbformat.v4.new_output("stream", name="stdout", text="a")
    path = notebook(tmp_path,[nbformat.v4.new_code_cell("pass", outputs=[output,output]),nbformat.v4.new_markdown_cell("x")])
    for limits, message in [(ResourceLimits(max_cells=1),"cell count"),(ResourceLimits(outputs_per_cell=1),"outputs per cell"),(ResourceLimits(json_nodes=2),"node count"),(ResourceLimits(json_depth=2),"nesting depth")]:
        with pytest.raises(ResourceLimitError, match=message):
            load_notebook(path, limits)


def test_depth_ignores_quoted_brackets():
    check_depth(json.dumps({"a": '[{["\\\\"' * 20}), 1)


@pytest.mark.parametrize("source", ['{"nbformat":4,"nbformat":4,"cells":[]}', '{"x":NaN}', '[]', '{"nbformat":4,"cells":[null]}', '{"nbformat":4,"cells":[{"outputs":1}]}', '{"nbformat":4,"cells":[{"outputs":[{"data":[]}]}]}'])
def test_malformed(tmp_path, source):
    path = tmp_path / "bad.ipynb"
    path.write_text(source)
    with pytest.raises(ValueError):
        load_notebook(path)


@pytest.mark.parametrize("renderer", [render_html, read_ipynb])
def test_aggregate_and_reset(tmp_path, renderer):
    path = notebook(tmp_path, [nbformat.v4.new_markdown_cell("a"*40), nbformat.v4.new_markdown_cell("b"*40)])
    before = path.read_bytes()
    with pytest.raises(ResourceLimitError, match="aggregate"):
        renderer(path, options=RenderOptions(limits=ResourceLimits(aggregate_bytes=70)))
    assert renderer(path)
    assert path.read_bytes() == before


def test_path_escape(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    outside = tmp_path / "secret.png"
    from PIL import Image
    Image.new("RGB", (1, 1)).save(outside)
    (root / "link.png").symlink_to(outside)
    for ref in ("../secret.png", "%2e%2e/secret.png", "link.png", "file:///etc/passwd"):
        assert _resolve(ref, root, {}) is None
    local = root / "local.png"
    local.write_bytes(outside.read_bytes())
    (root / "alias.png").symlink_to(local)
    assert _resolve("alias.png", root, {}).startswith("data:image/png")
    assert _resolve("attachment:x",root,{"x":1}) is None


def test_markdown_security(tmp_path):
    result = _markdown('[bad](data:text/html;base64,PHNjcmlwdD4=) ![remote](https://example.invalid/a.png) <script>alert(1)</script>',tmp_path,{})
    assert '<script>' not in result and '<img' not in result and 'href="data:' not in result
    assert not _allowed_attribute("a","href","javascript:alert(1)")
    assert not _allowed_attribute("img","src","https://example.invalid")
    assert not _allowed_attribute("a","href","https://[")
    assert "Unsupported saved output" in render_bundle({"text/plain":{}})

def test_legacy_v3_conversion(tmp_path):
    path = tmp_path / "legacy.ipynb"
    old = nbformat.v3.new_notebook(worksheets=[nbformat.v3.new_worksheet(cells=[nbformat.v3.new_text_cell("markdown", source="Legacy marker")])])
    nbformat.write(old, path)
    before = path.read_bytes()
    assert "Legacy marker" in render_html(path)
    assert path.read_bytes() == before


def test_float_overflow(tmp_path):
    path = tmp_path / "overflow.ipynb"
    path.write_text('{"nbformat":4,"cells":[],"metadata":{"bad":1e999}}')
    with pytest.raises(ValueError, match="non-finite JSON number"):
        load_notebook(path)


@pytest.mark.parametrize("renderer", [render_html, read_ipynb])
def test_repeated_local_images_budget(tmp_path, renderer):
    from PIL import Image
    Image.new("RGB", (10, 10)).save(tmp_path / "a.png")
    path = notebook(tmp_path, [nbformat.v4.new_markdown_cell(" ".join(["![a](a.png)"] * 40))])
    with pytest.raises(ResourceLimitError, match="aggregate"):
        renderer(path, options=RenderOptions(limits=ResourceLimits(aggregate_bytes=500)))
    assert renderer(path)


def test_no_follow_nested_directory(tmp_path):
    from PIL import Image
    root = tmp_path / "root"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    Image.new("RGB", (1, 1)).save(outside / "a.png")
    (root / "nested").symlink_to(outside, target_is_directory=True)
    assert _resolve("nested/a.png", root, {}) is None
