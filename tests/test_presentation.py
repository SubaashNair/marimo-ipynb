import re
import nbformat
import pytest
from marimo_ipynb import PresentationOptions, RenderOptions, read_ipynb
from marimo_ipynb.reader import render_html
from marimo_ipynb.presentation import HeadingIndex, safe_inline_paragraph
from marimo_ipynb.renderers.markdown import _native_parts, _safe_math

PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR1sAAAAASUVORK5CYII="


def sample(tmp_path):
    path = tmp_path / "presentation.ipynb"
    nbformat.write(nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_markdown_cell("# Introduction\n\n## Duplicate\n\n![Image](attachment:a.png)\n\nValues $x=1$ and $y=2$.",
                                      attachments={"a.png":{"image/png":PNG}}),
        nbformat.v4.new_code_cell("print('presentation code')",outputs=[nbformat.v4.new_output("stream",name="stdout",text="presentation output")]),
        nbformat.v4.new_markdown_cell("## Duplicate\n\n<script>alert(1)</script>"),
        nbformat.v4.new_raw_cell("raw text")
    ]),path)
    return path


@pytest.mark.parametrize("kwargs", [{"image_width":"101%"},{"image_width":"0px"},{"image_width":"50%;color:red"},{"image_width":5},{"image_alignment":"url(x)"},{"collapse_code":1},{"collapse_outputs":1},{"show_toc":1},{"show_cell_numbers":1},{"cell_spacing":9},{"cell_spacing":True},{"enhanced_math":1}])
def test_invalid_options(kwargs):
    with pytest.raises(ValueError):
        PresentationOptions(**kwargs)


def test_invalid_render_options():
    with pytest.raises(ValueError):
        RenderOptions(presentation={})


@pytest.mark.parametrize("name",["default","teaching","compact","report"])
def test_presets(name):
    assert isinstance(PresentationOptions.preset(name), PresentationOptions)


def test_unknown_preset():
    with pytest.raises(ValueError):
        PresentationOptions.preset("other")


def test_static_presentation(tmp_path):
    path = sample(tmp_path)
    options = RenderOptions(presentation=PresentationOptions(image_width="75%",image_alignment="center",collapse_code=True,collapse_outputs=True,show_toc=True,show_cell_numbers=True,cell_spacing=2))
    result = render_html(path,options=options)
    assert 'width:75%;margin:0 auto' in result
    assert 'max-width:100%;height:auto' in result
    assert '<details><summary>Code</summary>' in result
    assert '<details><summary>Saved outputs</summary>' in result
    assert 'Cell 4' in result and 'raw text' in result
    assert 'margin-bottom:16px' in result
    ids = re.findall(r'<h[1-6] id="([^"]+)"',result)
    assert len(ids)==len(set(ids))==3
    assert all('href="#'+anchor+'"' in result for anchor in ids)
    assert '<script>' not in result
    hidden = render_html(path,options=options,show_code=False,show_outputs=False)
    assert 'presentation code' not in hidden and 'presentation output' not in hidden


def test_default_unchanged(tmp_path):
    path = sample(tmp_path)
    assert render_html(path)==render_html(path,options=RenderOptions(presentation=PresentationOptions.preset("default")))


def test_native_presentation(tmp_path):
    path = sample(tmp_path)
    p = PresentationOptions.preset("teaching")
    result = read_ipynb(path,options=RenderOptions(presentation=p)).text
    assert "Contents" in result and "Introduction" in result and "Cell 1" in result
    assert "presentation output" in result and "raw text" in result


def test_empty_toc():
    idx = HeadingIndex()
    assert idx.add("<h2> </h2>") == "<h2> </h2>"
    assert idx.toc() == ""


@pytest.mark.parametrize("value,expected",[("Values $x=1$ and $y=2$.",True),("no math",False),("![x](url) $x$",False),("$x$ <script>",False),("$x$ and $\\href{a}{b}$",False),("$x$ $$y$$",False)])
def test_safe_math_paragraph(value,expected):
    assert safe_inline_paragraph(value,_safe_math) is expected


def test_enhanced_math(tmp_path):
    source = "Values $x=1$ and $y=2$."
    assert _native_parts(source,tmp_path,{},enhanced_math=True)==[source]
    assert not any(part.startswith("Values") for part in _native_parts(source,tmp_path,{}))


@pytest.mark.parametrize("collapse",[False,True])
def test_static_exact_budget(tmp_path,collapse):
    from marimo_ipynb import ResourceLimits, ResourceLimitError
    path = sample(tmp_path)
    p = PresentationOptions(show_toc=True,collapse_outputs=collapse,show_cell_numbers=True)
    rendered = render_html(path,options=RenderOptions(presentation=p))
    size = len(rendered.encode("utf-8"))
    assert len(render_html(path,options=RenderOptions(presentation=p,limits=ResourceLimits(aggregate_bytes=size))).encode("utf-8")) == size
    with pytest.raises(ResourceLimitError):
        render_html(path,options=RenderOptions(presentation=p,limits=ResourceLimits(aggregate_bytes=size-1)))


def test_static_output_budget_many(tmp_path):
    from marimo_ipynb import ResourceLimits, ResourceLimitError
    path = tmp_path/"outputs.ipynb"
    nbformat.write(nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell("pass",outputs=[nbformat.v4.new_output("stream",name="stdout",text="x"*1000) for _ in range(8)])]),path)
    with pytest.raises(ResourceLimitError):
        render_html(path,options=RenderOptions(presentation=PresentationOptions(collapse_outputs=True),limits=ResourceLimits(aggregate_bytes=3000)))
