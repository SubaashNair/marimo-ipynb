import html

def _pre(text):
    return '<pre><code>' + html.escape(text) + '</code></pre>'

def render_stream(output):
    label = 'Saved stderr' if output.get('name') == 'stderr' else 'Saved stdout'
    return '<p><strong>' + label + '</strong></p>' + _pre(output.get('text', ''))


def render_error(output):
    return '<p><strong>Saved exception</strong></p>' + _pre('\n'.join(output.get('traceback', [])) or str(output.get('evalue', '')))


def render_plain(payload, mime):
    return _pre(payload) if isinstance(payload, str) else None
