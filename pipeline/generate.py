"""Write the website's pages (Markdown) and menu (sidebar.json) from the clean data.

Everything in site/src/content/docs/ is deleted and rewritten on every run:
the pages are generated, never edited by hand.
"""

from __future__ import annotations

import json
import posixpath
import shutil
from pathlib import Path

from .checks import Problems
from .index import Department
from .text import md_block, md_inline, md_link, md_table_cell

SITE_TITLE = "Βάση Γνώσης ABC"
STATUS_PAGE = "katastasi"


def _url_dir(page: str) -> str:
    """'tmimata/det/index.md' -> 'tmimata/det', 'a/b.md' -> 'a/b', 'index.md' -> ''."""
    page = page.removesuffix(".md")
    if page == "index":
        return ""
    return page.removesuffix("/index")


def _rel(from_page: str, to_page: str) -> str:
    """A relative link between two pages, so the site works under any base address."""
    rel = posixpath.relpath(_url_dir(to_page) or ".", _url_dir(from_page) or ".")
    return "./" if rel == "." else rel + "/"


def _write(docs_dir: Path, page: str, title: str, body: str, description: str = "") -> None:
    front = [f"title: {json.dumps(title, ensure_ascii=False)}"]
    if description:
        front.append(f"description: {json.dumps(description, ensure_ascii=False)}")
    path = docs_dir / page
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\n" + "\n".join(front) + "\n---\n\n" + body.strip() + "\n", encoding="utf-8")


def _cell(cell: dict, block: bool = True) -> str:
    if cell.get("link"):
        return md_link(cell["text"], cell["link"])
    return md_block(cell["text"]) if block else md_inline(cell["text"])


def _count(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _tab_summary(tab: dict) -> str:
    if tab["kind"] == "qa":
        return _count(sum(len(g["items"]) for g in tab["groups"]), "ερώτηση", "ερωτήσεις")
    return _count(len(tab["rows"]), "γραμμή", "γραμμές")


# ---- pages ---------------------------------------------------------------

def _qa_body(tab: dict) -> str:
    out = []
    for group in tab["groups"]:
        out.append(f"## {md_inline(group['topic'])}")
        for item in group["items"]:
            if item["question"]["text"]:
                out.append(f"### {md_inline(item['question']['text'])}")
            if item["answer"]["text"]:
                out.append(_cell(item["answer"]))
            if "comments" in item:
                out.append(f"**Σχόλια:** {_cell(item['comments'])}")
            if "source" in item:
                out.append(f"**Πηγή:** {_cell(item['source'])}")
            for extra in item.get("extra", []):
                out.append(f"**{md_inline(extra['name'])}:** {_cell(extra)}")
    return "\n\n".join(out)


def _table_body(tab: dict) -> str:
    columns = [md_table_cell(c) or " " for c in tab["columns"]]
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in tab["rows"]:
        cells = [
            md_link(c["text"], c["link"], md_table_cell) if c.get("link") else md_table_cell(c["text"])
            for c in row["cells"]
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _tab_page(docs_dir: Path, file: dict, tab: dict) -> None:
    page = f"{file['path']}/{tab['slug']}.md"
    parts = [f"Από το αρχείο [{md_inline(file['title'])}]({_rel(page, file['path'] + '/index.md')})."]
    if tab.get("title"):
        parts.append(f"*{md_inline(tab['title'])}*")
    parts.append(_qa_body(tab) if tab["kind"] == "qa" else _table_body(tab))
    _write(docs_dir, page, tab["name"], "\n\n".join(parts),
           description=f"{file['title']} · {tab['name']}")


def _file_page(docs_dir: Path, file: dict, problems: Problems) -> None:
    page = f"{file['path']}/index.md"
    parts = []
    if file.get("stale"):
        parts.append(":::caution\nΤο αρχείο δεν διαβάστηκε στην τελευταία ενημέρωση. "
                     "Εμφανίζεται η τελευταία καλή έκδοση. Δείτε την "
                     f"[κατάσταση δεδομένων]({_rel(page, STATUS_PAGE + '.md')}).\n:::")
    facts = [f"**Τμήμα:** {md_inline(file['department_name'])}",
             f"**Τελευταία ενημέρωση:** {file['updated']}"]
    if file.get("link"):
        facts.append(f"**Πρωτότυπο:** {md_link('Άνοιγμα στο Google Drive', file['link'])}")
    parts.append("  \n".join(facts))
    parts.append("## Περιεχόμενα")
    parts.append("\n".join(
        f"- [{md_inline(tab['name'])}]({_rel(page, file['path'] + '/' + tab['slug'] + '.md')}): {_tab_summary(tab)}"
        for tab in file["tabs"]
    ) or "Δεν υπάρχει περιεχόμενο για δημοσίευση.")
    found = problems.for_file(file["title"])
    if found:
        parts.append(f"{_count(len(found), 'πρόβλημα', 'προβλήματα')} σε αυτό το αρχείο: "
                     f"[κατάσταση δεδομένων]({_rel(page, STATUS_PAGE + '.md')}).")
    _write(docs_dir, page, file["title"], "\n\n".join(parts), description=file["title"])
    for tab in file["tabs"]:
        _tab_page(docs_dir, file, tab)


def _file_list(from_page: str, files: list[dict]) -> str:
    return "\n".join(
        f"- [{md_inline(f['title'])}]({_rel(from_page, f['path'] + '/index.md')})" for f in files
    )


def _department_page(docs_dir: Path, dept: Department, slug: str, files: list[dict]) -> None:
    page = f"tmimata/{slug}/index.md"
    _write(docs_dir, page, f"{dept.short}: {dept.name}" if dept.name != dept.short else dept.short,
           "Όλα τα αρχεία του τμήματος:\n\n" + _file_list(page, files), description=dept.name)


def _home_page(docs_dir: Path, departments: list[tuple[Department, str, list]], general: list[dict],
               problems: Problems, generated_at: str) -> None:
    page = "index.md"
    parts = [
        "Όλη η γνώση της ομάδας Knowledge Management σε ένα σημείο. "
        "Χρησιμοποιήστε την **αναζήτηση** επάνω για να βρείτε μια απάντηση.",
        "## Τμήματα",
        "\n".join(f"- [{md_inline(d.short)}: {md_inline(d.name)}]({_rel(page, 'tmimata/' + s + '/index.md')})"
                  if d.name != d.short else f"- [{md_inline(d.short)}]({_rel(page, 'tmimata/' + s + '/index.md')})"
                  for d, s, _ in departments) or "Δεν υπάρχουν ακόμη αρχεία τμημάτων.",
    ]
    if general:
        parts += ["## Γενικά", _file_list(page, general)]
    parts.append(f"Τελευταία ενημέρωση: {generated_at} · "
                 f"[Κατάσταση δεδομένων]({_rel(page, STATUS_PAGE + '.md')}) "
                 f"({_count(len(problems), 'πρόβλημα', 'προβλήματα')})")
    _write(docs_dir, page, SITE_TITLE, "\n\n".join(parts), description="Η βάση γνώσης της ομάδας KM")


def _status_page(docs_dir: Path, files: list[dict], problems: Problems, generated_at: str) -> None:
    page = f"{STATUS_PAGE}.md"
    parts = [f"Τελευταία ενημέρωση: {generated_at}. "
             "Η σελίδα αυτή γράφεται αυτόματα σε κάθε ενημέρωση και δείχνει ό,τι πρέπει να διορθωθεί στα αρχεία."]
    if not problems.items:
        parts.append(":::tip\nΔεν βρέθηκαν προβλήματα.\n:::")
    else:
        parts.append(f"## Προβλήματα ({len(problems)})")
        ordered = sorted(problems.items, key=lambda p: (not p.serious, p.file, p.tab or "", p.row or 0))
        lines = ["| | Αρχείο | Καρτέλα | Γραμμή | Πρόβλημα |", "|---|---|---|---|---|"]
        for p in ordered:
            lines.append("| " + " | ".join([
                "⛔" if p.serious else "⚠️",
                md_table_cell(p.file), md_table_cell(p.tab or ""),
                str(p.row or ""), md_table_cell(p.message),
            ]) + " |")
        parts.append("\n".join(lines))
        parts.append("⛔ το αρχείο δεν ενημερώθηκε · ⚠️ το αρχείο δημοσιεύτηκε, αλλά κάτι πρέπει να διορθωθεί")

    skipped = [(f, name, reason) for f in files for name, reason in f.get("skipped_tabs", [])]
    if skipped:
        parts.append("## Καρτέλες που δεν δημοσιεύονται")
        parts.append("Αυτές οι καρτέλες παραλείπονται σκόπιμα.")
        lines = ["| Αρχείο | Καρτέλα | Λόγος |", "|---|---|---|"]
        lines += [f"| {md_table_cell(f['title'])} | {md_table_cell(n)} | {md_table_cell(r)} |" for f, n, r in skipped]
        parts.append("\n".join(lines))
    _write(docs_dir, page, "Κατάσταση δεδομένων", "\n\n".join(parts))


# ---- menu ----------------------------------------------------------------

def _file_menu(file: dict) -> dict:
    return {
        "label": file["title"],
        "collapsed": True,
        "items": [{"label": "Επισκόπηση", "slug": file["path"]}]
        + [{"label": tab["name"], "slug": f"{file['path']}/{tab['slug']}"} for tab in file["tabs"]],
    }


def _sidebar(departments: list[tuple[Department, str, list]], general: list[dict]) -> list:
    menu = []
    if departments:
        menu.append({"label": "Τμήματα", "items": [
            {"label": d.short, "collapsed": True,
             "items": [{"label": "Όλα τα αρχεία", "slug": f"tmimata/{s}"}] + [_file_menu(f) for f in files]}
            for d, s, files in departments
        ]})
    if general:
        menu.append({"label": "Γενικά", "items": [_file_menu(f) for f in general]})
    menu.append({"label": "Κατάσταση δεδομένων", "slug": STATUS_PAGE})
    return menu


# ---- entry point ---------------------------------------------------------

def generate(files: list[dict], departments: dict[str, Department], problems: Problems,
             docs_dir: Path, sidebar_path: Path, generated_at: str) -> int:
    """Write every page. Returns the number of pages written."""
    if docs_dir.exists():
        shutil.rmtree(docs_dir)
    docs_dir.mkdir(parents=True)

    general = [f for f in files if f["general"]]
    by_department: dict[str, list[dict]] = {}
    for f in files:
        if not f["general"]:
            by_department.setdefault(f["department_key"], []).append(f)
    dept_list = sorted(
        ((departments[key], files_[0]["department_slug"], files_) for key, files_ in by_department.items()),
        key=lambda d: (d[0].order, d[0].short),
    )

    _home_page(docs_dir, dept_list, general, problems, generated_at)
    for dept, slug, dept_files in dept_list:
        _department_page(docs_dir, dept, slug, dept_files)
    for f in files:
        _file_page(docs_dir, f, problems)
    _status_page(docs_dir, files, problems, generated_at)

    sidebar_path.parent.mkdir(parents=True, exist_ok=True)
    sidebar_path.write_text(json.dumps(_sidebar(dept_list, general), ensure_ascii=False, indent=2),
                            encoding="utf-8")
    return sum(1 for _ in docs_dir.rglob("*.md"))
