"""Q&A tabs: questions and answers, grouped by topic (template 1 in docs/03-templates.md)."""

from __future__ import annotations

from ..checks import Problems
from ..text import normalize_name
from ..workbook import Cell, Tab

# Column name (normalized) -> role. Accepted other names are listed here too.
ROLES = {
    "ΘΕΜΑ": "topic",
    "ΘΕΜΑΤΟΛΟΓΙΑ": "topic",
    "ΕΡΩΤΗΣΗ": "question",
    "ΑΠΑΝΤΗΣΗ": "answer",
    "ΣΧΟΛΙΑ": "comments",
    "ΠΗΓΗ": "source",
    "ΕΠΑΛΗΘΕΥΣΗ": "verified",
    "VERIFIED BY": "verified",
}
# Never published: may hold staff names and phone numbers.
PRIVATE_ROLES = {"verified"}


def _roles(header: list[str]) -> dict[int, str]:
    return {i: ROLES[normalize_name(h)] for i, h in enumerate(header) if normalize_name(h) in ROLES}


def matches(tab: Tab) -> bool:
    roles = set(_roles(tab.header).values())
    return {"question", "answer"} <= roles


def convert(tab: Tab, file_title: str, problems: Problems) -> dict:
    roles = _roles(tab.header)
    # A first column with data but no name, before the questions, is the topic
    # (FAQs ΔΕΤ → Γραμματεία has this). Read it, and ask for the name to be added.
    if "topic" not in roles.values() and tab.header and tab.header[0] == "" and 0 not in roles:
        if any(row.cells[0].value for row in tab.rows):
            roles[0] = "topic"
            problems.add(file_title, "Η πρώτη στήλη δεν έχει τίτλο. Διαβάστηκε ως ΘΕΜΑ· "
                         "γράψτε «ΘΕΜΑ» στην κεφαλίδα.", tab.name, tab.header_row)
    column_of = {role: i for i, role in roles.items()}
    extra_columns = [i for i, h in enumerate(tab.header) if i not in roles]

    def get(row, role) -> Cell:
        i = column_of.get(role)
        return row.cells[i] if i is not None else Cell()

    groups: dict[str, list[dict]] = {}
    seen_questions: dict[str, int] = {}
    for row in tab.rows:
        question, answer = get(row, "question"), get(row, "answer")
        comments, source = get(row, "comments"), get(row, "source")
        extras = [(tab.header[i] or f"Στήλη {i + 1}", row.cells[i]) for i in extra_columns if row.cells[i].text]
        if not (question.text or answer.text or comments.text or source.text or extras):
            continue  # only a merged topic cell reaches this row: nothing to show

        if not question.text:
            problems.add(file_title, "Λείπει η ερώτηση (η απάντηση εμφανίζεται χωρίς ερώτηση).", tab.name, row.number)
        if not answer.text:
            problems.add(file_title, "Λείπει η απάντηση.", tab.name, row.number)
        if question.text:
            key = normalize_name(question.text)
            if key in seen_questions:
                problems.add(file_title, f"Η ίδια ερώτηση υπάρχει και στη γραμμή {seen_questions[key]}.",
                             tab.name, row.number)
            else:
                seen_questions[key] = row.number

        topic = get(row, "topic").value or tab.name
        item = {
            "row": row.number,
            "question": question.to_json(),
            "answer": answer.to_json(),
        }
        if comments.text:
            item["comments"] = comments.to_json()
        if source.text:
            item["source"] = source.to_json()
        if extras:
            item["extra"] = [{"name": name, **cell.to_json()} for name, cell in extras]
        groups.setdefault(topic, []).append(item)

    return {
        "kind": "qa",
        "groups": [{"topic": topic, "items": items} for topic, items in groups.items()],
    }
