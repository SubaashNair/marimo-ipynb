"""Opt-in presentation settings; no notebook-provided CSS or HTML is trusted."""
from dataclasses import dataclass
from html import escape
import re
from uuid import uuid4
from markdown_it import MarkdownIt


@dataclass(frozen=True)
class PresentationOptions:
    image_width: str = "100%"
    image_alignment: str = "left"
    collapse_code: bool = False
    collapse_outputs: bool = False
    show_toc: bool = False
    show_cell_numbers: bool = False
    cell_spacing: int = 1
    enhanced_math: bool = False

    def __post_init__(self):
        if not isinstance(self.image_width, str) or not re.fullmatch(r"(?:[1-9][0-9]?|100)%|[1-9][0-9]{0,3}px", self.image_width):
            raise ValueError("image_width must be 1–100% or 1–9999px")
        if self.image_alignment not in ("left", "center", "right"):
            raise ValueError("invalid image_alignment")
        for name in ("collapse_code", "collapse_outputs", "show_toc", "show_cell_numbers", "enhanced_math"):
            if type(getattr(self, name)) is not bool:
                raise ValueError(name + " must be boolean")
        if type(self.cell_spacing) is not int or not 0 <= self.cell_spacing <= 8:
            raise ValueError("cell_spacing must be 0–8")

    @classmethod
    def preset(cls, name):
        if name == "default":
            return cls()
        if name == "teaching":
            return cls(image_width="85%", image_alignment="center", collapse_code=True,
                       show_toc=True, show_cell_numbers=True, cell_spacing=2, enhanced_math=True)
        if name == "compact":
            return cls(collapse_code=True, collapse_outputs=True, cell_spacing=0)
        if name == "report":
            return cls(image_width="90%", image_alignment="center", collapse_code=True,
                       show_toc=True, cell_spacing=2, enhanced_math=True)
        raise ValueError("unknown presentation preset")


def style_images(markup, options):
    # Only called on library-generated, sanitized HTML. No raw notebook HTML.
    if options.image_width == "100%" and options.image_alignment == "left":
        return markup
    margins = {"left": "0 auto 0 0", "center": "0 auto", "right": "0 0 0 auto"}
    style = ("display:block;max-width:100%;height:auto;width:" + options.image_width +
             ";margin:" + margins[options.image_alignment])
    return markup.replace("<img src=", '<img style="' + style + '" src=')


def details(label, markup):
    return '<details><summary>' + escape(label) + '</summary>' + markup + '</details>'


def cell_label(index):
    return '<p><strong>Cell ' + str(index) + '</strong></p>'


class HeadingIndex:
    """Per-render unique IDs; headings are indexed from sanitized rendered HTML."""
    def __init__(self):
        self.prefix = "mip-" + uuid4().hex
        self.entries = []

    def add(self, markup):
        def replace(match):
            level, body = match.group(1), match.group(2)
            from html import unescape
            title = unescape(re.sub(r"<[^>]*>", "", body)).strip()[:200]
            if not title:
                return match.group(0)
            anchor = self.prefix + "-" + str(len(self.entries) + 1)
            self.entries.append((int(level), title, anchor))
            return '<h' + level + ' id="' + anchor + '">' + body + '</h' + level + '>'
        return re.sub(r"<h([1-6])>(.*?)</h\1>", replace, markup, flags=re.S)

    def toc(self):
        if not self.entries:
            return ""
        links = "".join('<li style="margin-left:' + str((level-1)*12) + 'px"><a href="#' +
                        anchor + '">' + escape(title) + '</a></li>'
                        for level, title, anchor in self.entries)
        return '<nav aria-label="Notebook contents"><strong>Contents</strong><ul>' + links + '</ul></nav>'


def safe_inline_paragraph(block, check_math):
    # Native Markdown only for plain prose with one or more validated math spans.
    # No links, HTML, raw escapes, emphasis or nested Markdown constructs.
    spans = list(re.finditer(r"(?<!\$)\$([^$\n]+)\$(?!\$)", block))
    if not spans:
        return False
    cursor = 0
    for span in spans:
        if not re.fullmatch(r"[^$\n<>!\x60\[\]*_&\\#|~]*", block[cursor:span.start()]):
            return False
        if not check_math(span.group(1)):
            return False
        cursor = span.end()
    return bool(re.fullmatch(r"[^$\n<>!\x60\[\]*_&\\#|~]*", block[cursor:]))
