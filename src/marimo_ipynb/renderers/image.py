import base64
import binascii
import os
import stat
from io import BytesIO
from PIL import Image
from ..limits import ensure_capacity, ResourceLimitError, current_limits, current_cache
from pathlib import Path
from urllib.parse import unquote, urlsplit

_MAX_IMAGE = 10 * 1024 * 1024
_MIMES = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp'}

_FORMATS = {"image/png": "PNG", "image/jpeg": "JPEG", "image/gif": "GIF", "image/webp": "WEBP"}


def _within_dimensions(size, limits):
    width, height = size
    return (0 < width <= limits.image_max_dimension and
            0 < height <= limits.image_max_dimension and
            width * height <= limits.image_max_pixels)


def _validate_raster(data, mime):
    """Probe only the declared format; bound canvas and animation work.

    Pillow may parse metadata or decode a previous animation frame during
    seek. Never call load() or change Pillow's process-wide safety settings.
    """
    limits = current_limits()
    try:
        with Image.open(BytesIO(data), formats=[_FORMATS[mime]]) as image:
            if image.format != _FORMATS[mime] or not _within_dimensions(image.size, limits):
                return False
            total = 0
            for index in range(limits.image_max_frames + 1):
                try:
                    image.seek(index)
                except EOFError:
                    return index > 0
                if index == limits.image_max_frames or not _within_dimensions(image.size, limits):
                    return False
                total += image.width * image.height
                if total > limits.image_max_total_pixels:
                    return False
    except (OSError, ValueError, SyntaxError, TypeError, OverflowError,
            Image.DecompressionBombError, Image.DecompressionBombWarning):
        return False
    return False


def _image_data(data, mime):
    if mime not in _MIMES.values():
        return None
    try:
        if isinstance(data, str):
            if len(data) > 4 * ((_MAX_IMAGE + 2) // 3):
                return None
            data = base64.b64decode(data, validate=True)
        if not isinstance(data, bytes) or len(data) > _MAX_IMAGE:
            return None
    except (ValueError, TypeError, binascii.Error):
        return None
    signatures = {'image/png': b'\x89PNG\r\n\x1a\n', 'image/jpeg': b'\xff\xd8\xff', 'image/gif': b'GIF8', 'image/webp': b'RIFF'}
    if not data.startswith(signatures[mime]) or (mime == 'image/webp' and data[8:12] != b'WEBP'):
        return None
    cache = current_cache()
    key = cache.key(data,mime) if cache is not None else None
    cached = cache.get(key) if cache is not None else None
    if cached is not None:
        ensure_capacity(len(cached))
        return cached
    if not _validate_raster(data, mime):
        return None
    ensure_capacity(4 * ((len(data) + 2) // 3) + len(mime) + 13)
    uri = f'data:{mime};base64,' + base64.b64encode(data).decode('ascii')
    if cache is not None:
        cache.put(key, uri)
    return uri


def _resolve(src, root, attachments):
    if src.startswith('attachment:'):
        bundle = attachments.get(unquote(src[len('attachment:'):]), {})
        if not isinstance(bundle, dict):
            return None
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
        if relative.is_absolute() or '..' in relative.parts:
            return None
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file() or path.stat().st_size > _MAX_IMAGE:
            return None
        mime = _MIMES.get(path.suffix.lower())
        if not mime:
            return None
        # Open resolved components without following symlinks where supported.
        # The original path may be a symlink within root; its resolved target
        # is opened relative to a directory descriptor instead.
        if os.open in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW"):
            flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0)
            fd = os.open(root, flags | os.O_DIRECTORY)
            try:
                parts = path.relative_to(root).parts
                for component in parts[:-1]:
                    child = os.open(component, flags | os.O_DIRECTORY, dir_fd=fd)
                    os.close(fd)
                    fd = child
                file_fd = os.open(parts[-1], flags, dir_fd=fd)
                with os.fdopen(file_fd, "rb") as stream:
                    if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                        return None
                    return _image_data(stream.read(_MAX_IMAGE + 1), mime)
            finally:
                os.close(fd)
        with path.open('rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                return None
            return _image_data(stream.read(_MAX_IMAGE + 1), mime)
    except ResourceLimitError:
        raise
    except (OSError, ValueError, RuntimeError):
        return None
