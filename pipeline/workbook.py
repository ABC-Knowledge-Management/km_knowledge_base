"""Read an .xlsx file into plain tabs: a header row and data rows of clean text.

Handles what today's files do: a title row above the header, merged cells,
numbers stored as 8181.0, '-' used for "nothing", hyperlinks (inserted links
and =HYPERLINK formulas). Skips hidden tabs, private tabs (name starts with _)
and cover or contents tabs.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass, field
from pathlib import Path

import openpyxl

from .text import normalize_name

SKIPPED_TAB_NAMES = {"ΕΞΩΦΥΛΛΟ", "ΠΕΡΙΕΧΟΜΕΝΑ"}
PLACEHOLDERS = {"-", "--", "—", "–"}
ERROR_VALUES = {"#REF!", "#DIV/0!", "#ERROR!", "#VALUE!", "#N/A", "#NAME?", "#NUM!", "#NULL!"}
HEADER_SEARCH_ROWS = 5
_HYPERLINK_FORMULA = re.compile(r'^=\s*HYPERLINK\(\s*"([^"]+)"', re.IGNORECASE)


@dataclass
class Cell:
    text: str = ""
    link: str | None = None
    # For a cell inside a merged range (not its top-left cell): the range's value.
    # Lets a topic written once in a merged cell apply to every row it covers.
    inherited: str = ""

    @property
    def value(self) -> str:
        return self.text or self.inherited

    def to_json(self) -> dict:
        data = {"text": self.text}
        if self.link:
            data["link"] = self.link
        return data


@dataclass
class Row:
    number: int  # the row number in the sheet, for messages to the KM team
    cells: list[Cell]


@dataclass
class Tab:
    name: str
    title: str  # text written above the header row, if any
    header: list[str]
    header_row: int
    rows: list[Row] = field(default_factory=list)


@dataclass
class Workbook:
    tabs: list[Tab]
    skipped: list[tuple[str, str]]  # (tab name, reason)


def clean_value(value: object) -> str:
    """Any cell value as clean text."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "ΝΑΙ" if value else "ΟΧΙ"
    if isinstance(value, float):
        return str(int(value)) if value.is_integer() else str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, datetime.datetime):
        if value.time() == datetime.time(0):
            return value.strftime("%d/%m/%Y")
        return value.strftime("%d/%m/%Y %H:%M")
    if isinstance(value, datetime.date):
        return value.strftime("%d/%m/%Y")
    if isinstance(value, datetime.time):
        return value.strftime("%H:%M")
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join(line.rstrip() for line in text.split("\n")).strip()
    return "" if text in PLACEHOLDERS else text


def read_workbook(path: Path) -> Workbook:
    # Two views of the same file: cached values (what people see) and formulas
    # (to recover the address of =HYPERLINK(...) cells).
    values = openpyxl.load_workbook(path, data_only=True)
    formulas = openpyxl.load_workbook(path, data_only=False)
    tabs: list[Tab] = []
    skipped: list[tuple[str, str]] = []
    for ws in values.worksheets:
        name = ws.title.strip()
        if ws.sheet_state != "visible":
            skipped.append((name, "κρυφή καρτέλα"))
        elif name.startswith("_"):
            skipped.append((name, "ιδιωτική καρτέλα (το όνομα αρχίζει με _)"))
        elif normalize_name(name) in SKIPPED_TAB_NAMES:
            skipped.append((name, "εξώφυλλο ή περιεχόμενα"))
        else:
            tab = _read_tab(name, ws, formulas[ws.title])
            if tab is None:
                skipped.append((name, "κενή καρτέλα"))
            else:
                tabs.append(tab)
    return Workbook(tabs=tabs, skipped=skipped)


def _read_grid(ws, formula_ws) -> dict[tuple[int, int], Cell]:
    grid: dict[tuple[int, int], Cell] = {}
    for row in ws.iter_rows():
        for c in row:
            hyperlink = getattr(c, "hyperlink", None)
            if c.value is None and hyperlink is None:
                continue
            text = clean_value(c.value)
            link = hyperlink.target if hyperlink is not None and hyperlink.target else None
            if link is None:
                formula = formula_ws.cell(row=c.row, column=c.column).value
                if isinstance(formula, str):
                    match = _HYPERLINK_FORMULA.match(formula)
                    link = match.group(1) if match else None
            if text or link:
                grid[(c.row, c.column)] = Cell(text=text or (link or ""), link=link)

    for merged in ws.merged_cells.ranges:
        top_left = grid.get((merged.min_row, merged.min_col))
        if top_left is None:
            continue
        for r in range(merged.min_row, merged.max_row + 1):
            for col in range(merged.min_col, merged.max_col + 1):
                if (r, col) != (merged.min_row, merged.min_col):
                    grid.setdefault((r, col), Cell()).inherited = top_left.text
    return grid


def _read_tab(name: str, ws, formula_ws) -> Tab | None:
    grid = _read_grid(ws, formula_ws)
    filled = {pos for pos, cell in grid.items() if cell.text}
    if not filled:
        return None
    row_numbers = sorted({r for r, _ in filled})
    first_col = min(col for _, col in filled)
    last_col = max(col for _, col in filled)
    columns = range(first_col, last_col + 1)

    def texts(r: int) -> list[str]:
        return [grid[(r, col)].text for col in columns if (r, col) in grid and grid[(r, col)].text]

    # The header is the first row (among the first few) with at least two filled
    # cells. Single-value rows above it are a title, e.g. "ΜΑΘΗΜΑΤΑ ΔΕΤ".
    header_row = row_numbers[0]
    for r in row_numbers[:HEADER_SEARCH_ROWS]:
        if len(texts(r)) >= 2:
            header_row = r
            break
    title = " · ".join(t for r in row_numbers if r < header_row for t in texts(r))
    header = [grid[(header_row, col)].text if (header_row, col) in grid else "" for col in columns]

    rows = [
        Row(number=r, cells=[grid.get((r, col), Cell()) for col in columns])
        for r in row_numbers
        if r > header_row
    ]
    return Tab(name=name, title=title, header=header, header_row=header_row, rows=rows)
