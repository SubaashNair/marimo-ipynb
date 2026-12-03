import base64
from io import BytesIO
import json
import nbformat
import pytest
from PIL import Image
from marimo_ipynb import (read_ipynb_with_diagnostics, render_html_with_diagnostics, RenderOptions,
                          ResourceLimits, ResourceLimitError, PresentationOptions, DiagnosticCode)
from marimo_ipynb.cache import RasterCache
from marimo_ipynb.reader import render_html
from marimo_ipynb.renderers import image


def sample(tmp_path):
    buffer = BytesIO()
    Image.new("RGB",(8,8)).save(buffer,format="PNG")
    raster = base64.b64encode(buffer.getvalue()).decode()
    data = [
        {"image/png":raster},
        {"image/png":raster},
        {"image/png":"bad","text/plain":"private marker"},
        {"application/vnd.plotly.v1+json":{"data":[]},"text/plain":"chart fallback"},
        {"application/vnd.dataresource+json":{"bad":1},"text/plain":"table fallback"},
        {"application/x-private-secret":"private marker"},
        {"application/vnd.plotly.v1+json":{"data":[{"x":[1],"y":[2]}]},"text/plain":"plotly fallback"},
        {"application/vnd.dataresource+json":{"schema":{"fields":[{"name":"x"}]},"data":[{"x":1}]}}
    ]
    path = tmp_path/"private-name.ipynb"
    cells = [nbformat.v4.new_markdown_cell("# private marker"),
             nbformat.v4.new_code_cell("pass",outputs=[nbformat.v4.new_output("display_data",data=d) for d in data]+[nbformat.v4.new_output("stream",name="stdout",text="private marker")])]
    nbformat.write(nbformat.v4.new_notebook(cells=cells),path)
    return path


@pytest.mark.parametrize("render",[read_ipynb_with_diagnostics,render_html_with_diagnostics])
@pytest.mark.parametrize("presentation",[PresentationOptions(),PresentationOptions.preset("teaching")])
def test_diagnostics(tmp_path,render,presentation):
    path = sample(tmp_path)
    result = render(path,options=RenderOptions(rich_tables=True,interactive_plotly=True,presentation=presentation))
    d = result.diagnostics
    assert len(d.cells)==2 and len(d.outputs)==9
    assert [o.output for o in d.outputs]==list(range(1,10))
    assert all(o.cell==2 for o in d.outputs)
    assert d.outputs[0].selected_mime=="image/png"
    assert d.outputs[2].status=="fallback"
    assert DiagnosticCode.INVALID_IMAGE in d.outputs[2].reasons
    assert d.outputs[5].status=="rejected"
    assert d.cache.hits==1
    assert d.resources.notebook_bytes==path.stat().st_size
    assert d.resources.presentation_bytes>0
    assert d.seconds>=d.load_seconds>=0
    assert "private" not in json.dumps(d.to_records())


def test_hidden_and_disabled(tmp_path):
    path = sample(tmp_path)
    d = render_html_with_diagnostics(path,show_code=False,show_outputs=False).diagnostics
    assert d.cells[1].status=="hidden"
    assert all(o.status=="hidden" for o in d.outputs)
    d = render_html_with_diagnostics(path).diagnostics
    assert DiagnosticCode.FEATURE_DISABLED in d.outputs[3].reasons


def test_cache_isolation_and_budget(tmp_path,monkeypatch):
    path=sample(tmp_path)
    calls=[]
    original=image._validate_raster
    def probe(data,mime):
        calls.append(mime)
        return original(data,mime)
    monkeypatch.setattr(image,"_validate_raster",probe)
    a=render_html_with_diagnostics(path)
    assert len(calls)==1
    b=render_html_with_diagnostics(path,options=RenderOptions(cache_images=False))
    assert len(calls)==3
    assert a.content==b.content
    assert a.diagnostics.resources.presentation_bytes==b.diagnostics.resources.presentation_bytes
    assert b.diagnostics.cache.hits==0
    render_html(path)
    assert len(calls)==4
    with pytest.raises(ResourceLimitError):
        render_html_with_diagnostics(path,options=RenderOptions(limits=ResourceLimits(aggregate_bytes=100)))
    assert render_html_with_diagnostics(path).diagnostics.cache.hits==1


def test_cache_eviction():
    c=RasterCache(max_entries=2,max_bytes=600)
    a,b,d=[c.key(x,"image/png") for x in (b"a",b"b",b"d")]
    assert c.get(a) is None
    c.put(a,"a")
    c.put(b,"b")
    assert c.get(a)=="a"
    c.put(d,"d")
    assert c.get(b) is None
    c.put(a,"changed")
    c.put(b,"x"*1000)
    assert c.stats().entries==2 and c.stats().evictions==1
    assert c.stats().retained_bytes<=600


def test_cache_option():
    with pytest.raises(ValueError):
        RenderOptions(cache_images=1)


@pytest.mark.parametrize("native",[False,True])
def test_cache_hits_cannot_bypass_budget(tmp_path,native):
    from marimo_ipynb.limits import rendering_budget, charge
    buf=BytesIO()
    Image.new("RGB",(8,8)).save(buf,format="PNG")
    data=buf.getvalue()
    uri=image._image_data(data,"image/png")
    with rendering_budget(ResourceLimits(aggregate_bytes=len(uri)*2-1),cache_enabled=native):
        assert image._image_data(data,"image/png")==uri
        charge(len(uri))
        with pytest.raises(ResourceLimitError):
            image._image_data(data,"image/png")


def test_cache_does_not_cross_limits_or_mime(tmp_path):
    from marimo_ipynb.limits import rendering_budget
    buf=BytesIO()
    Image.new("RGB",(8,8)).save(buf,format="PNG")
    data=buf.getvalue()
    with rendering_budget(ResourceLimits()):
        assert image._image_data(data,"image/png")
        assert image._image_data(data,"image/jpeg") is None
        assert image._image_data(data,"image/png")
    with rendering_budget(ResourceLimits(image_max_pixels=1)):
        assert image._image_data(data,"image/png") is None


def test_cache_local_file_change_and_symlink(tmp_path):
    from marimo_ipynb.limits import rendering_budget
    root=tmp_path/"root"
    root.mkdir()
    path=root/"image.png"
    outside=tmp_path/"outside.png"
    Image.new("RGB",(8,8),"red").save(path)
    Image.new("RGB",(8,8),"blue").save(outside)
    with rendering_budget(ResourceLimits()):
        first=image._resolve("image.png",root,{})
        assert first
        Image.new("RGB",(8,8),"green").save(path)
        second=image._resolve("image.png",root,{})
        assert second and second!=first
        path.unlink()
        path.symlink_to(outside)
        assert image._resolve("image.png",root,{}) is None


def test_diagnostics_context_after_failure(tmp_path):
    from marimo_ipynb.diagnostics import current
    path=sample(tmp_path)
    with pytest.raises(ResourceLimitError):
        read_ipynb_with_diagnostics(path,options=RenderOptions(limits=ResourceLimits(notebook_bytes=1)))
    assert current() is None
    assert len(read_ipynb_with_diagnostics(path).diagnostics.cells)==2


def test_invalid_raster_not_cached():
    from marimo_ipynb.limits import rendering_budget,current_cache
    with rendering_budget(ResourceLimits()):
        bad=b"\x89PNG\r\n\x1a\n"+b"bad"
        assert image._image_data(bad,"image/png") is None
        assert image._image_data(bad,"image/png") is None
        stats=current_cache().stats()
        assert stats.entries==0 and stats.misses==2 and stats.hits==0
