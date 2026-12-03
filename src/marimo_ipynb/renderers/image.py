import base64
import binascii
from pathlib import Path
from urllib.parse import unquote, urlsplit

_MAX_IMAGE = 10 * 1024 * 1024
_MIMES = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp'}

def _image_data(data, mime):
    if mime not in _MIMES.values():
        return None
    try:
        if isinstance(data, str):
            if len(data) > 2 * _MAX_IMAGE:
                return None
            data = base64.b64decode(data, validate=True)
        if not isinstance(data, bytes) or len(data) > _MAX_IMAGE:
            return None
    except (ValueError, TypeError, binascii.Error):
        return None
    signatures = {'image/png': b'\x89PNG\r\n\x1a\n', 'image/jpeg': b'\xff\xd8\xff', 'image/gif': b'GIF8', 'image/webp': b'RIFF'}
    if not data.startswith(signatures[mime]) or (mime == 'image/webp' and data[8:12] != b'WEBP'):
        return None
    return f'data:{mime};base64,' + base64.b64encode(data).decode('ascii')


def _resolve(src, root, attachments):
    if src.startswith('attachment:'):
        bundle = attachments.get(unquote(src[len('attachment:'):]), {})
        for mime in _MIMES.values():
            if mime in bundle:
                result = _image_data(bundle[mime], mime)
                if result:
                    return result
        return None
    try:
        url = urlsplit(src)
        if url.scheme or url.netloc or url.query or url.fragment:
            return None
        relative = Path(unquote(url.path))
        if relative.is_absolute():
            return None
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file() or path.stat().st_size > _MAX_IMAGE:
            return None
        mime = _MIMES.get(path.suffix.lower())
        return _image_data(path.read_bytes(), mime) if mime else None
    except (OSError, ValueError, RuntimeError):
        return None
