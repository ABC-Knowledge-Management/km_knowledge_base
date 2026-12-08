"""Any other tab: shown as a table, every column as it is (template 5 in docs/03-templates.md)."""

from __future__ import annotations

from ..checks import Problems
from ..workbook import Tab


def convert(tab: Tab, file_title: str, problems: Problems) -> dict:
    columns = [h or "" for h in tab.header]
    for i, name in enumerate(columns):
        if not name and any(row.cells[i].text for row in tab.rows):
            problems.add(file_title, f"Η στήλη {i + 1} έχει δεδομένα αλλά δεν έχει τίτλο.",
                         tab.name, tab.header_row)
    return {
        "kind": "table",
        "columns": columns,
        "rows": [
            {"row": row.number, "cells": [c.to_json() for c in row.cells]}
            for row in tab.rows
        ],
    }
