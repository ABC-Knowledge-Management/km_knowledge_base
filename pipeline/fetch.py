"""Download the spreadsheets listed in the index.

No Google API and no password: the Drive folder is shared as
"Anyone with the link can view", so each file has a public download address.

Two kinds of file live in Drive and each has its own address:
- a native Google Sheet:      docs.google.com/spreadsheets/d/<ID>/export?format=xlsx
- an uploaded .xlsx file:     drive.google.com/uc?export=download&id=<ID>
  (its normal link contains "rtpof=true")
A local path is also accepted, for development.
"""

from __future__ import annotations

import re
import urllib.error
import urllib.request
from pathlib import Path

_ID_PATTERNS = (
    re.compile(r"/d/([\w-]{20,})"),          # .../spreadsheets/d/<ID>/edit, .../file/d/<ID>/view
    re.compile(r"[?&]id=([\w-]{20,})"),      # ...?id=<ID>
)

TIMEOUT_SECONDS = 60


class FetchError(Exception):
    """A file could not be downloaded. The message is plain Greek for the KM team."""


def is_url(link: str) -> bool:
    return link.startswith(("http://", "https://"))


def file_id(link: str) -> str:
    for pattern in _ID_PATTERNS:
        match = pattern.search(link)
        if match:
            return match.group(1)
    raise FetchError(f"Δεν βρέθηκε το αναγνωριστικό του αρχείου στον σύνδεσμο: {link}")


def download_urls(link: str) -> list[str]:
    """The addresses to try, most likely first."""
    fid = file_id(link)
    sheet = f"https://docs.google.com/spreadsheets/d/{fid}/export?format=xlsx"
    upload = f"https://drive.google.com/uc?export=download&id={fid}"
    if "rtpof=true" in link or "/file/d/" in link:
        return [upload, sheet]
    return [sheet, upload]


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "km-knowledge-base"})
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return response.read()


def _looks_like_xlsx(data: bytes) -> bool:
    # An .xlsx is a zip file; zip files start with "PK".
    return data[:2] == b"PK"


def fetch(link: str, dest: Path) -> Path:
    """Get one file (download it, or copy a local path) and save it as dest."""
    if not is_url(link):
        source = Path(link)
        if not source.is_file():
            raise FetchError(f"Το αρχείο δεν υπάρχει: {link}")
        data = source.read_bytes()
        if not _looks_like_xlsx(data):
            raise FetchError(f"Το αρχείο δεν είναι .xlsx: {link}")
    else:
        data = b""
        for url in download_urls(link):
            try:
                data = _get(url)
            except (urllib.error.URLError, TimeoutError):
                continue
            if _looks_like_xlsx(data):
                break
        else:
            raise FetchError(
                "Το αρχείο δεν κατέβηκε. Ελέγξτε ότι ο σύνδεσμος είναι σωστός και ότι το αρχείο "
                "είναι κοινόχρηστο ως «Οποιοσδήποτε έχει τον σύνδεσμο: Προβολή»."
            )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return dest
