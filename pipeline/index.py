"""Read the index: which files to publish, and the list of departments.

The index is the Google Sheet "Κατάλογος" (tabs "Αρχεία" and "Τμήματα", see
docs/03-templates.md). While developing, two local CSV files stand in for it:
index.sample.csv (the "Αρχεία" tab) and departments.sample.csv ("Τμήματα").
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from .checks import Problems
from .fetch import fetch, is_url
from .text import normalize_name
from .workbook import read_workbook

INDEX_LABEL = "Κατάλογος (index)"
GENERAL = "ΓΕΝΙΚΑ"  # normalized name of the general section "Γενικά"
REQUIRED = ["ΤΜΗΜΑ", "ΕΙΔΟΣ", "ΤΙΤΛΟΣ", "ΣΥΝΔΕΣΜΟΣ", "ΔΗΜΟΣΙΕΥΣΗ"]


class IndexProblem(Exception):
    """The index itself cannot be read. Nothing is published; the website keeps its last version."""


@dataclass
class Department:
    short: str
    name: str
    order: int


@dataclass
class Entry:
    department: str   # short name as written, e.g. "ΔΕΤ" or "Γενικά"
    kind: str
    title: str
    link: str
    row: int

    @property
    def is_general(self) -> bool:
        return normalize_name(self.department) == GENERAL


def _rows_from_csv(path: Path) -> list[tuple[int, dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return [
            (number, {normalize_name(k or ""): (v or "").strip() for k, v in row.items()})
            for number, row in enumerate(reader, start=2)
        ]


def _rows_from_tab(tab) -> list[tuple[int, dict[str, str]]]:
    names = [normalize_name(h) for h in tab.header]
    return [(row.number, {n: c.link or c.text for n, c in zip(names, row.cells)}) for row in tab.rows]


def _load(source: str, downloads: Path) -> tuple[list, list | None]:
    """Rows of "Αρχεία" and, if available, of "Τμήματα"."""
    if is_url(source):
        workbook = read_workbook(fetch(source, downloads / "_index.xlsx"))
        tabs = {normalize_name(t.name): t for t in workbook.tabs}
        if "ΑΡΧΕΙΑ" not in tabs:
            raise IndexProblem("Ο κατάλογος δεν έχει καρτέλα «Αρχεία».")
        departments = _rows_from_tab(tabs["ΤΜΗΜΑΤΑ"]) if "ΤΜΗΜΑΤΑ" in tabs else None
        return _rows_from_tab(tabs["ΑΡΧΕΙΑ"]), departments
    path = Path(source)
    if not path.is_file():
        raise IndexProblem(f"Ο κατάλογος δεν βρέθηκε: {source}")
    return _rows_from_csv(path), None


def read_departments(rows: list[tuple[int, dict[str, str]]]) -> dict[str, Department]:
    departments = {}
    for number, row in rows:
        short = row.get("ΣΥΝΤΟΜΟΓΡΑΦΙΑ", "")
        if not short:
            continue
        try:
            order = int(float(row.get("ΣΕΙΡΑ") or 999))
        except ValueError:
            order = 999
        departments[normalize_name(short)] = Department(short, row.get("ΟΝΟΜΑ") or short, order)
    return departments


def read_index(source: str, departments_csv: Path | None, downloads: Path,
               problems: Problems) -> tuple[list[Entry], dict[str, Department]]:
    file_rows, department_rows = _load(source, downloads)
    if department_rows is None and departments_csv is not None and departments_csv.is_file():
        department_rows = _rows_from_csv(departments_csv)
    departments = read_departments(department_rows or [])

    if file_rows:
        missing = [c for c in REQUIRED if c not in file_rows[0][1]]
        if missing:
            raise IndexProblem("Στον κατάλογο λείπουν οι στήλες: " + ", ".join(missing))

    entries = []
    for number, row in file_rows:
        title, link = row["ΤΙΤΛΟΣ"], row["ΣΥΝΔΕΣΜΟΣ"]
        if not any(row.values()):
            continue
        publish = normalize_name(row["ΔΗΜΟΣΙΕΥΣΗ"])
        if publish == "ΟΧΙ":
            continue
        if publish != "ΝΑΙ":
            problems.add(INDEX_LABEL, f"Η στήλη Δημοσίευση πρέπει να είναι ΝΑΙ ή ΟΧΙ (γράφει «{row['ΔΗΜΟΣΙΕΥΣΗ']}»). "
                         "Το αρχείο δεν δημοσιεύτηκε.", "Αρχεία", number)
            continue
        if not title or not link:
            problems.add(INDEX_LABEL, "Λείπει ο Τίτλος ή ο Σύνδεσμος. Το αρχείο δεν δημοσιεύτηκε.", "Αρχεία", number)
            continue
        entry = Entry(row["ΤΜΗΜΑ"], row["ΕΙΔΟΣ"], title, link, number)
        if not entry.is_general and normalize_name(entry.department) not in departments:
            problems.add(INDEX_LABEL, f"Το τμήμα «{entry.department}» δεν υπάρχει στην καρτέλα «Τμήματα».",
                         "Αρχεία", number)
            departments[normalize_name(entry.department)] = Department(entry.department, entry.department, 999)
        entries.append(entry)
    return entries, departments
