"""Regression tests for uncovered release-candidate input and fallback paths."""
import base64
from pathlib import Path

import nbformat
import pytest

from marimo_ipynb.reader import (
    _image_data, _resolve, _output, _native_parts, _safe_math,
    render_html, read_ipynb,
)

PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII="


@pytest.mark.parametrize("data,mime", [
    (PNG, "image/svg+xml"),
    ("not valid base64!", "image/png"),
    (b"not a PNG", "image/png"),
    (b"RIFF0000WAVE", "image/webp"),
    (None, "image/png"),
])
def test_invalid_image_data(data, mime):
    assert _image_data(data, mime) is None


def test_image_size_limits(monkeypatch):
    monkeypatch.setattr("marimo_ipynb.renderers.image._MAX_IMAGE", 8)
    assert _image_data("A" * 20, "image/png") is None
    assert _image_data(b"123456789", "image/png") is None


def test_attachment_fallback(tmp_path):
    assert _resolve("attachment:missing.png", tmp_path, {}) is None
    from io import BytesIO
    from PIL import Image
    buffer = BytesIO()
    Image.new("RGB", (1, 1)).save(buffer, format="JPEG")
    bundle = {"pic": {"image/png": "broken", "image/jpeg": base64.b64encode(buffer.getvalue()).decode()}}
    assert _resolve("attachment:pic", tmp_path, bundle).startswith("data:image/jpeg;base64,")
    assert _resolve("attachment:pic", tmp_path, {"pic": {"image/png": "broken"}}) is None


def test_local_image_rejections(tmp_path, monkeypatch):
    path = tmp_path / "image.png"
    path.write_bytes(base64.b64decode(PNG))
    (tmp_path / "image.txt").write_bytes(path.read_bytes())
    for ref in (str(path), "image.png?x=1", "image.png#x", "missing.png", "image.txt", "//example.invalid/image.png"):
        assert _resolve(ref, tmp_path, {}) is None
    monkeypatch.setattr("marimo_ipynb.renderers.image._MAX_IMAGE", 8)
    assert _resolve("image.png", tmp_path, {}) is None


def test_unreadable_image(tmp_path, monkeypatch):
    (tmp_path / "image.png").write_bytes(base64.b64decode(PNG))
    def denied(self):
        raise PermissionError("synthetic read failure")
    import os
    if os.open in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW"):
        def denied_open(*args, **kwargs):
            raise PermissionError("synthetic read failure")
        # Keep capability detection working after patching the function.
        monkeypatch.setattr(os, "supports_dir_fd", {denied_open})
        monkeypatch.setattr(os, "open", denied_open)
    else:
        monkeypatch.setattr(Path, "open", lambda *args, **kwargs: denied(args[0]))
    assert _resolve("image.png", tmp_path, {}) is None


def test_output_fallbacks():
    assert "Saved stderr" in _output({"output_type": "stream", "name": "stderr", "text": "message"})
    assert "fallback error" in _output({"output_type": "error", "evalue": "fallback error"})
    assert "plain fallback" in _output({"output_type": "display_data", "data": {"image/png": "invalid", "text/plain": "plain fallback"}})
    assert "Unsupported saved output" in _output({"output_type": "display_data", "data": {}})


@pytest.mark.parametrize("renderer", [render_html, read_ipynb])
def test_wrong_extension(tmp_path, renderer):
    path = tmp_path / "notebook.txt"
    path.write_text("{}")
    with pytest.raises(ValueError, match="Expected an .ipynb file"):
        renderer(path)


@pytest.mark.parametrize("expression", ["", " ", "a" * 4097, "x@2", "x<2", "x>2", r"x\%", r"\unknown{x}"])
def test_rejected_math(expression):
    assert not _safe_math(expression)


def test_native_fallbacks(tmp_path):
    fence = chr(96) * 3
    source = fence + "unknown-language\nexample\n" + fence
    assert _native_parts(source, tmp_path, {})[0].startswith(fence + "text\n")
    source = r"Inline $\unknown{x}$."
    assert _native_parts(source, tmp_path, {})[0].startswith("<p>")


def test_raw_cell_and_unknown_language(tmp_path):
    path = tmp_path / "raw.ipynb"
    nbformat.write(nbformat.v4.new_notebook(
        metadata={"language_info": {"name": "unknown-language"}},
        cells=[nbformat.v4.new_raw_cell("raw marker"), nbformat.v4.new_code_cell("code marker")],
    ), path)
    result = read_ipynb(path).text
    assert "raw marker" in result
    assert "code marker" in result
    hidden = read_ipynb(path, show_code=False).text
    assert "raw marker" in hidden
    assert "code marker" not in hidden
