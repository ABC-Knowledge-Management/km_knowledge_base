"""Run every step: read the index, fetch, convert, check, write the pages.

    uv run python -m pipeline                          (uses index.sample.csv)
    uv run python -m pipeline --index <CSV path or Google Sheets link>

A file that cannot be fetched or read keeps its last good version (from data/);
the rest still publishes. Only a broken index stops the run.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from .checks import Problems
from .fetch import FetchError, fetch, is_url
from .generate import generate
from .index import Entry, IndexProblem, read_index
from .kinds import convert_tab
from .text import normalize_name, slugify, unique_slug
from .workbook import read_workbook

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOWNLOADS_DIR = ROOT / "downloads"
DOCS_DIR = ROOT / "site" / "src" / "content" / "docs"
SIDEBAR_PATH = ROOT / "site" / "src" / "generated" / "sidebar.json"
ATHENS = ZoneInfo("Europe/Athens")


def page_path(entry: Entry, used: set[str]) -> str:
    """Where a file's pages live: 'tmimata/det/p-s-det' or 'genika/erasmus'."""
    if entry.is_general:
        return f"genika/{unique_slug(entry.title, used)}"
    return f"tmimata/{slugify(entry.department)}/{unique_slug(entry.title, used)}"


def convert_file(entry: Entry, path: str, xlsx: Path, departments, problems: Problems, now: str) -> dict:
    workbook = read_workbook(xlsx)
    tab_slugs: set[str] = set()
    tabs = []
    for tab in workbook.tabs:
        data = convert_tab(tab, entry.title, problems)
        tabs.append({"name": tab.name, "slug": unique_slug(tab.name, tab_slugs), "title": tab.title, **data})
    key = normalize_name(entry.department)
    return {
        "title": entry.title,
        "kind": entry.kind,
        "general": entry.is_general,
        "department_key": key,
        "department_slug": slugify(entry.department),
        "department_name": "Γενικά" if entry.is_general else departments[key].name,
        "link": entry.link if is_url(entry.link) else None,
        "path": path,
        "updated": now,
        "skipped_tabs": workbook.skipped,
        "tabs": tabs,
    }


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="python -m pipeline", description=__doc__.splitlines()[0])
    parser.add_argument("--index", default=str(ROOT / "index.sample.csv"),
                        help="the index: a local CSV or the link of the Google Sheet 'Κατάλογος'")
    parser.add_argument("--departments", default=str(ROOT / "departments.sample.csv"),
                        help="local CSV of departments, used when the index is a CSV")
    args = parser.parse_args(argv)

    now = datetime.datetime.now(ATHENS).strftime("%d/%m/%Y %H:%M")
    problems = Problems()
    try:
        entries, departments = read_index(args.index, Path(args.departments), DOWNLOADS_DIR, problems)
    except (IndexProblem, FetchError) as error:
        print(f"ΣΦΑΛΜΑ: ο κατάλογος δεν διαβάστηκε: {error}", file=sys.stderr)
        return 1

    used_paths: set[str] = set()
    files = []
    for entry in entries:
        path = page_path(entry, used_paths)
        data_file = DATA_DIR / f"{path}.json"
        try:
            xlsx = fetch(entry.link, DOWNLOADS_DIR / f"{path}.xlsx")
            data = convert_file(entry, path, xlsx, departments, problems, now)
        except Exception as error:  # one broken file must never stop the others
            reason = str(error) if isinstance(error, FetchError) else f"Το αρχείο δεν διαβάστηκε ({error})."
            if data_file.is_file():
                problems.add(entry.title, reason + " Εμφανίζεται η τελευταία καλή έκδοση.", serious=True)
                data = json.loads(data_file.read_text(encoding="utf-8"))
                data["stale"] = True
            else:
                problems.add(entry.title, reason + " Δεν υπάρχει προηγούμενη έκδοση· το αρχείο λείπει από τον ιστότοπο.",
                             serious=True)
                continue
        else:
            data_file.parent.mkdir(parents=True, exist_ok=True)
            data_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        files.append(data)
        print(f"  {entry.title}: {len(data['tabs'])} καρτέλες" + (" (παλιά έκδοση)" if data.get("stale") else ""))

    (DATA_DIR / "problems.json").parent.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "problems.json").write_text(json.dumps(problems.to_json(), ensure_ascii=False, indent=2),
                                            encoding="utf-8")

    pages = generate(files, departments, problems, DOCS_DIR, SIDEBAR_PATH, now)
    print(f"Έτοιμο: {len(files)} αρχεία, {pages} σελίδες, {len(problems)} προβλήματα.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
