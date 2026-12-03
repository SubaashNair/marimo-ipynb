"""Small, allocation-safe image limit and fallback regression fixtures."""
import base64
from io import BytesIO
import struct
import zlib

import nbformat
import pytest
from PIL import Image
from marimo_ipynb import RenderOptions, ResourceLimits, read_ipynb
from marimo_ipynb.limits import rendering_budget
from marimo_ipynb.reader import render_html
from marimo_ipynb.renderers.image import _image_data, _resolve
from marimo_ipynb.registry import render_bundle


def image_bytes(fmt, size=(8, 6)):
    buffer = BytesIO()
    Image.new("RGB", size, "red").save(buffer, format=fmt)
    return buffer.getvalue()


@pytest.mark.parametrize("fmt,mime", [("PNG","image/png"),("JPEG","image/jpeg"),("GIF","image/gif"),("WEBP","image/webp")])
def test_raster_dimensions(fmt, mime):
    data = image_bytes(fmt)
    with rendering_budget(ResourceLimits(image_max_dimension=8,image_max_pixels=48)):
        assert _image_data(data,mime).startswith("data:" + mime)
    with rendering_budget(ResourceLimits(image_max_dimension=7)):
        assert _image_data(data,mime) is None
    with rendering_budget(ResourceLimits(image_max_pixels=47)):
        assert _image_data(data,mime) is None


def test_oversized_header_without_allocating_pixels():
    data = bytearray(image_bytes("PNG"))
    # Change only IHDR and its CRC, not the compressed pixel payload.
    data[16:24] = struct.pack(">II", 100000, 100000)
    data[29:33] = struct.pack(">I", zlib.crc32(data[12:29]) & 0xffffffff)
    assert len(data) < 1024
    assert _image_data(bytes(data),"image/png") is None


def test_pillow_bomb_error(monkeypatch):
    monkeypatch.setattr(Image,"MAX_IMAGE_PIXELS",10)
    assert _image_data(image_bytes("PNG"),"image/png") is None


def test_animation_budget():
    buffer = BytesIO()
    frames = [Image.new("RGB",(8,6),color) for color in ("red","green","blue")]
    frames[0].save(buffer,format="GIF",save_all=True,append_images=frames[1:],duration=50,loop=0)
    data = buffer.getvalue()
    with rendering_budget(ResourceLimits(image_max_frames=3,image_max_total_pixels=144)):
        assert _image_data(data,"image/gif")
    with rendering_budget(ResourceLimits(image_max_frames=2)):
        assert _image_data(data,"image/gif") is None
    with rendering_budget(ResourceLimits(image_max_total_pixels=143)):
        assert _image_data(data,"image/gif") is None


@pytest.mark.parametrize("mime,data",[("image/png",b"\x89PNG\r\n\x1a\nfixture"),("image/jpeg",b"\xff\xd8\xff\x00"),("image/gif",b"GIF89a"),("image/webp",b"RIFF0000WEBP")])
def test_truncated_headers(mime,data):
    assert _image_data(data,mime) is None


def test_mime_mismatch():
    assert _image_data(image_bytes("PNG"),"image/jpeg") is None


@pytest.mark.parametrize("renderer",[render_html,read_ipynb])
def test_all_image_sources_and_fallback(tmp_path,renderer):
    data = image_bytes("PNG",(12,8))
    encoded = base64.b64encode(data).decode()
    (tmp_path/"local.png").write_bytes(data)
    path = tmp_path/"sample.ipynb"
    nbformat.write(nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_markdown_cell("![local](local.png) ![attached](attachment:a.png)",attachments={"a.png":{"image/png":encoded}}),
        nbformat.v4.new_code_cell("pass",outputs=[nbformat.v4.new_output("display_data",data={"image/png":encoded,"text/plain":"Oversized raster fallback"})])
    ]),path)
    result = renderer(path,options=RenderOptions(limits=ResourceLimits(image_max_pixels=50)))
    text = result if isinstance(result,str) else result.text
    assert "Oversized raster fallback" in text
    assert text.count("Image unavailable") == 2
    assert "data:image/png;base64," not in text


def test_rejected_raster_uses_text():
    data = base64.b64encode(image_bytes("PNG")).decode()
    with rendering_budget(ResourceLimits(image_max_pixels=1)):
        assert "fallback" in render_bundle({"image/png":data,"text/plain":"fallback"})
