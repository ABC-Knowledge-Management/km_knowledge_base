"""One converter per kind of tab. Each turns a Tab into clean, JSON-ready data.

For now: Q&A tabs (ΕΡΩΤΗΣΗ + ΑΠΑΝΤΗΣΗ columns) and plain tables (everything else).
Course catalogue, programme rules and steps come in roadmap step 5.
"""

from __future__ import annotations

from ..checks import Problems
from ..workbook import ERROR_VALUES, Tab
from . import qa, table


def convert_tab(tab: Tab, file_title: str, problems: Problems) -> dict:
    for row in tab.rows:
        for cell in row.cells:
            if cell.text in ERROR_VALUES:
                problems.add(file_title, f"Χαλασμένος τύπος: {cell.text}", tab.name, row.number)

    if qa.matches(tab):
        return qa.convert(tab, file_title, problems)
    return table.convert(tab, file_title, problems)
