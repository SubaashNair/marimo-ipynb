from marimo_ipynb.registry import MimeRenderer, render_bundle, render_output


def test_registry_order_and_single_result():
    calls = []
    def first(payload, mime):
        calls.append(mime)
        return 'first'
    def second(payload, mime):
        calls.append(mime)
        return 'second'
    registry = (MimeRenderer(('a', 'b'), first), MimeRenderer(('c',), second))
    assert render_bundle({'c': 3, 'b': 2, 'a': 1}, registry) == 'first'
    assert calls == ['a']


def test_registry_rejected_payload_falls_through():
    registry = (MimeRenderer(('a', 'b'), lambda value, mime: None if mime == 'a' else 'valid'),)
    assert render_bundle({'a': 1, 'b': 2}, registry) == 'valid'


def test_registry_unregistered_content_not_rendered():
    assert 'Unsupported saved output' in render_bundle({'text/html': '<script>bad()</script>'})


def test_default_registry_raster_before_text():
    import base64
    from io import BytesIO
    from PIL import Image
    buffer = BytesIO()
    Image.new('RGB', (1, 1)).save(buffer, format='PNG')
    payload = base64.b64encode(buffer.getvalue()).decode()
    result = render_output({'output_type': 'display_data', 'data': {'text/plain': 'fallback', 'image/png': payload}})
    assert result.startswith('<img')
    assert 'fallback' not in result


def test_registry_does_not_hide_internal_errors():
    import pytest
    def broken(payload, mime):
        raise RuntimeError('renderer defect')
    with pytest.raises(RuntimeError, match='renderer defect'):
        render_bundle({'a': 1}, (MimeRenderer(('a',), broken),))
