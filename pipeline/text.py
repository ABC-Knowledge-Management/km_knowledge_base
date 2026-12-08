"""Small text helpers: Greek-to-Latin slugs and Markdown escaping."""

from __future__ import annotations

import re
import unicodedata

_GREEK_TO_LATIN = {
    "α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "i", "θ": "th",
    "ι": "i", "κ": "k", "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o", "π": "p",
    "ρ": "r", "σ": "s", "ς": "s", "τ": "t", "υ": "y", "φ": "f", "χ": "ch", "ψ": "ps",
    "ω": "o", "&": "-kai-",
}


def strip_accents(text: str) -> str:
    """'Πρακτική Άσκηση' -> 'Πρακτικη Ασκηση'."""
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def normalize_name(text: str) -> str:
    """Compare names loosely: no accents, upper case, single spaces, no trailing dots.

    'Verified by...' -> 'VERIFIED BY', ' Θεματολογία ' -> 'ΘΕΜΑΤΟΛΟΓΙΑ'.
    """
    text = re.sub(r"\s+", " ", strip_accents(text)).strip().upper()
    return text.rstrip(".… ").strip()


def slugify(text: str, fallback: str = "selida") -> str:
    """Turn a Greek title into a web address part: 'Πρακτική Άσκηση' -> 'praktiki-askisi'."""
    text = strip_accents(text).lower().replace("ου", "ou")
    latin = "".join(_GREEK_TO_LATIN.get(ch, ch) for ch in text)
    slug = re.sub(r"[^a-z0-9]+", "-", latin).strip("-")
    return slug or fallback


def unique_slug(text: str, used: set[str]) -> str:
    """Like slugify, but adds -2, -3… if the slug is already taken."""
    base = slugify(text)
    slug, n = base, 2
    while slug in used:
        slug, n = f"{base}-{n}", n + 1
    used.add(slug)
    return slug


# Characters that mean something in Markdown (or HTML) and must be shown literally.
_MD_SPECIAL = re.compile(r"([\\`*_\[\]<>|~#{}])")
_LINE_START_NUMBERED = re.compile(r"^(\s*\d+)([.)])(\s)")
_LINE_START_MARKER = re.compile(r"^(\s*)([-+=])")


def _escape_line(line: str) -> str:
    line = _MD_SPECIAL.sub(r"\\\1", line)
    line = _LINE_START_NUMBERED.sub(r"\1\\\2\3", line)
    return _LINE_START_MARKER.sub(r"\1\\\2", line)


def md_inline(text: str) -> str:
    """One line of literal text (for headings): line breaks become spaces."""
    return _escape_line(" ".join(text.split()))


def md_block(text: str) -> str:
    """Literal text that keeps its line breaks and empty-line paragraphs."""
    paragraphs = re.split(r"\n\s*\n", text.strip())
    return "\n\n".join(
        "  \n".join(_escape_line(line) for line in p.split("\n")) for p in paragraphs
    )


def md_table_cell(text: str) -> str:
    """Literal text inside a table cell: line breaks become <br>."""
    return "<br>".join(_escape_line(line) for line in text.strip().split("\n"))


def md_link(text: str, url: str | None, inline=md_inline) -> str:
    """A Markdown link, or plain text if the address is not a web or e-mail address."""
    shown = inline(text) if text else ""
    if not url or not url.startswith(("http://", "https://", "mailto:")):
        return shown
    safe_url = url.replace(" ", "%20").replace("<", "%3C").replace(">", "%3E")
    return f"[{shown or safe_url}](<{safe_url}>)"
