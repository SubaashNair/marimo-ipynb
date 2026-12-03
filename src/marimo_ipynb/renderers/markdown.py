import html
import bleach
from bleach.css_sanitizer import CSSSanitizer
from markdown_it import MarkdownIt
from .image import _resolve
from .code import _code_fence
from ..limits import ensure_capacity
from ..presentation import safe_inline_paragraph

_TAGS = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'strong', 'em', 's', 'blockquote', 'pre', 'code', 'hr', 'br', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'a', 'img']

def _allowed_attribute(tag, name, value):
    if tag == "a":
        if name == "title":
            return True
        if name == "href":
            from urllib.parse import urlsplit
            try:
                return urlsplit(value).scheme.lower() in {"", "http", "https", "mailto"}
            except ValueError:
                return False
        return False
    if tag == "img":
        return name == "alt" or (name == "src" and value.startswith(("data:image/png;base64,", "data:image/jpeg;base64,", "data:image/gif;base64,", "data:image/webp;base64,")))
    return name in {"code": ["class"], "ol": ["start"], "th": ["style"], "td": ["style"]}.get(tag, [])


def _markdown(source, root, attachments):
    md = MarkdownIt('commonmark', {'html': False}).enable(['table', 'strikethrough'])
    image_bytes = 0
    def image(tokens, idx, options, env):
        nonlocal image_bytes
        token = tokens[idx]
        alt = html.escape(token.content, quote=True)
        data = _resolve(token.attrGet('src') or '', root, attachments)
        result = f'<img src="{data}" alt="{alt}">' if data else f'<em>[Image unavailable: {alt}]</em>'
        image_bytes += len(result.encode('utf-8'))
        ensure_capacity(image_bytes)
        return result
    md.renderer.rules['image'] = image
    return bleach.clean(md.render(source), tags=_TAGS, attributes=_allowed_attribute, css_sanitizer=CSSSanitizer(allowed_css_properties=['text-align']), protocols=['http', 'https', 'mailto', 'data'], strip=True)

def _native_markdown(source, root, attachments):
    """Use sanitized HTML inside the native Markdown styling context.

    Raw notebook HTML is escaped by markdown-it before sanitization.
    Only the image resolver can introduce actual image elements.
    """
    return _markdown(source, root, attachments)


def _native_parts(source, root, attachments, *, enhanced_math=False):
    """Preserve top-level fences and standalone math; sanitize other blocks.

    Never forward arbitrary raw Markdown to mo.md. Inline math is inserted
    only from plain text tokens and restricted to a conservative TeX subset.
    """
    import re

    md = MarkdownIt('commonmark', {'html': False}).enable(['table', 'strikethrough'])
    lines = source.splitlines(keepends=True)
    parts = []
    cursor = 0
    for token in md.parse(source):
        if token.level != 0 or not token.map or token.type not in {'fence', 'paragraph_open'}:
            continue
        start, end = token.map
        block = ''.join(lines[start:end]).strip()
        if token.type == 'fence':
            language = token.info.strip().split(maxsplit=1)[0] if token.info.strip() else 'text'
            if language not in {'python', 'py', 'sql', 'bash', 'sh', 'r', 'julia', 'javascript', 'json', 'text', 'yaml'}:
                language = 'text'
            native = _code_fence(token.content.rstrip('\n'), language)
        elif block.startswith('$$') and block.endswith('$$') and len(block) > 4 and _safe_math(block[2:-2]):
            native = block
        elif enhanced_math and safe_inline_paragraph(block, _safe_math):
            native = block
        elif re.fullmatch(r"[^$\n<>!\x60\[\]*_&\\]*\$[^$\n]+\$[^$\n<>!\x60\[\]*_&\\]*", block):
            expression = block.split('$')[1]
            if not _safe_math(expression):
                continue
            native = block
        else:
            continue
        if start > cursor:
            parts.append(_native_markdown(''.join(lines[cursor:start]), root, attachments))
        parts.append(native)
        cursor = end
    if cursor < len(lines):
        parts.append(_native_markdown(''.join(lines[cursor:]), root, attachments))
    return parts


def _safe_math(expression):
    """Conservative allowlist for basic educational expressions, not all TeX."""
    import re

    if not expression.strip() or len(expression) > 4096:
        return False
    if not re.fullmatch(r"[a-zA-Z0-9\s\\{}_^=+\-*/().,|:;!<>]+", expression):
        return False
    # Avoid HTML and TeX commands that create links, styles, or definitions.
    if '<' in expression or '>' in expression:
        return False
    commands = set(re.findall(r"\\([A-Za-z]+)", expression))
    allowed = {'frac', 'dfrac', 'tfrac', 'sum', 'prod', 'sqrt', 'int', 'lim', 'log', 'ln', 'exp', 'sin', 'cos', 'tan', 'alpha', 'beta', 'gamma', 'delta', 'theta', 'lambda', 'mu', 'sigma', 'pi', 'rho', 'epsilon', 'infty', 'cdot', 'times', 'pm', 'leq', 'geq', 'neq', 'left', 'right', 'bar', 'hat', 'vec', 'partial', 'nabla', 'overline', 'mathbb', 'mathrm', 'mathbf'}
    return commands <= allowed and not re.search(r'\\(?![A-Za-z])', expression)
