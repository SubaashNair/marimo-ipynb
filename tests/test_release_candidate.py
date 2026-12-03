"""Release contract and representative saved data-science notebook regressions."""
from dataclasses import fields, FrozenInstanceError
import inspect
import json
import base64
from io import BytesIO
from pathlib import Path

import nbformat
import pytest
import marimo_ipynb as mip
from marimo_ipynb.reader import render_html
from PIL import Image


def test_export_contract():
    assert set(mip.__all__)=={
        "read_ipynb","RenderOptions","ResourceLimits","ResourceLimitError","PresentationOptions",
        "read_ipynb_with_diagnostics","render_html_with_diagnostics","RenderResult","RenderDiagnostics",
        "CellDiagnostic","OutputDiagnostic","ResourceUsage","CacheStats","DiagnosticCode"
    }
    assert all(hasattr(mip,name) for name in mip.__all__)


@pytest.mark.parametrize("fn",[mip.read_ipynb,mip.read_ipynb_with_diagnostics,mip.render_html_with_diagnostics,render_html])
def test_signature_contract(fn):
    parameters=inspect.signature(fn).parameters
    assert list(parameters)==["path","show_code","show_outputs","options"]
    assert parameters["path"].kind==inspect.Parameter.POSITIONAL_OR_KEYWORD
    assert [parameters[name].default for name in ("show_code","show_outputs","options")]==[True,True,None]
    assert all(parameters[name].kind==inspect.Parameter.KEYWORD_ONLY for name in ("show_code","show_outputs","options"))


def test_configuration_contract():
    assert [f.name for f in fields(mip.RenderOptions)]==["rich_tables","table_page_size","interactive_plotly","limits","presentation","cache_images"]
    a=mip.RenderOptions(False,20,False)
    assert a==mip.RenderOptions()
    assert a.cache_images and a.limits.aggregate_bytes==50*1024*1024
    assert a.presentation==mip.PresentationOptions.preset("default")
    with pytest.raises(FrozenInstanceError):
        a.cache_images=False


def test_diagnostic_contract():
    assert [f.name for f in fields(mip.RenderDiagnostics)]==["seconds","load_seconds","cells","outputs","resources","cache"]
    assert [f.name for f in fields(mip.OutputDiagnostic)]==["cell","output","selected_mime","status","reasons","seconds"]
    assert [f.name for f in fields(mip.CellDiagnostic)]==["cell","kind","status","seconds","presentation_bytes"]
    assert set(c.value for c in mip.DiagnosticCode)=={"rendered","hidden_by_option","unsupported_mime","feature_disabled","invalid_image","invalid_table","invalid_plotly","optional_dependency_missing","fallback_selected"}


def raster():
    b=BytesIO()
    Image.new("RGB",(32,16),"blue").save(b,format="PNG")
    return base64.b64encode(b.getvalue()).decode()


@pytest.fixture
def analytics_notebook(tmp_path):
    import pandas as pd
    import plotly.express as px
    df=pd.DataFrame({"region":["North","South","East"],"sales":[150,210,180]})
    chart=px.bar(df,x="region",y="sales",title="Regional sales")
    path=tmp_path/"Analysis with spaces.ipynb"
    png=raster()
    (tmp_path/"local plot.png").write_bytes(base64.b64decode(png))
    cells=[
        nbformat.v4.new_markdown_cell("# Regional sales analysis\n\n![Local](local%20plot.png)\n\n![Attachment](attachment:plot.png)\n\nMean $x=180$.",attachments={"plot.png":{"image/png":png}}),
        nbformat.v4.new_code_cell("from pathlib import Path\nPath('executed.txt').write_text('bad')",outputs=[
            nbformat.v4.new_output("display_data",data={"text/html":df.to_html(),"text/plain":df.to_string()}),
            nbformat.v4.new_output("display_data",data={"application/vnd.plotly.v1+json":json.loads(chart.to_json()),"text/plain":"Chart fallback"}),
            nbformat.v4.new_output("display_data",data={"image/png":png}),
            nbformat.v4.new_output("stream",name="stdout",text="Analysis complete"),
            nbformat.v4.new_output("error",ename="ValueError",evalue="Saved error",traceback=["ValueError: Saved error"])
        ]),
        nbformat.v4.new_markdown_cell("## Limitations\n\n<script>never_run()</script>\n\n![Remote](https://example.invalid/plot.png)"),
        nbformat.v4.new_raw_cell("Raw analysis note")
    ]
    nbformat.write(nbformat.v4.new_notebook(cells=cells,metadata={"language_info":{"name":"python"}}),path)
    return path


@pytest.mark.parametrize("preset",["default","teaching","compact","report"])
def test_realistic_analytics(tmp_path,monkeypatch,analytics_notebook,preset):
    monkeypatch.chdir(tmp_path)
    before=analytics_notebook.read_bytes()
    options=mip.RenderOptions(rich_tables=True,interactive_plotly=True,presentation=mip.PresentationOptions.preset(preset))
    result=mip.read_ipynb_with_diagnostics(analytics_notebook,options=options)
    assert [o.selected_mime for o in result.diagnostics.outputs]==["text/html","application/vnd.plotly.v1+json","image/png","stream","error"]
    assert "marimo-table" in result.content.text and "marimo-plotly" in result.content.text
    html=render_html(analytics_notebook,options=options)
    assert "Regional sales analysis" in html and "Chart fallback" in html and "Raw analysis note" in html
    assert "data:image/png;base64," in html and "<script>" not in html
    assert "src=\"https://example.invalid" not in html
    assert analytics_notebook.read_bytes()==before and not Path("executed.txt").exists()


def test_legacy_visibility(tmp_path,analytics_notebook):
    html=render_html(analytics_notebook,show_code=False,show_outputs=False)
    assert "Raw analysis note" in html and "Regional sales analysis" in html
    assert "executed.txt" not in html and "Analysis complete" not in html


@pytest.mark.parametrize("version",[1,2])
def test_legacy_conversion(tmp_path,version):
    # Construct using nbformat's historical serializers, not invented v4 fields.
    if version==1:
        old=nbformat.v1.new_notebook(cells=[nbformat.v1.new_text_cell("Legacy version one")])
        marker="Legacy version one"
    else:
        old=nbformat.v2.new_notebook(worksheets=[nbformat.v2.new_worksheet(cells=[nbformat.v2.new_text_cell("markdown",source="Legacy version two")])])
        marker="Legacy version two"
    path=tmp_path/"legacy.ipynb"
    nbformat.write(old,path,version=nbformat.NO_CONVERT)
    original=path.read_bytes()
    assert marker in render_html(path)
    assert marker in mip.read_ipynb(path).text
    assert original==path.read_bytes()


@pytest.mark.parametrize("payload",[{},{"cells":[{"cell_type":"markdown","source":"not v1"}]},{"cells":[None]},{"cells":[{"cell_type":"text","text":5}]},{"cells":[],"nbformat_minor":5},{"cells":[],"worksheets":[]}])
def test_reject_unversioned_non_v1(tmp_path,payload):
    path=tmp_path/"invalid.ipynb"
    path.write_text(json.dumps(payload),encoding="utf-8")
    with pytest.raises(ValueError,match="supported notebook version"):
        render_html(path)
