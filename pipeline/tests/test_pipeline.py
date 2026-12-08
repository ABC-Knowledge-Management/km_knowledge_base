"""Automatic tests. Run with: uv run pytest"""

from __future__ import annotations

import datetime

import openpyxl
import pytest

from pipeline.checks import Problems
from pipeline.fetch import FetchError, download_urls, fetch, file_id
from pipeline.kinds import convert_tab
from pipeline.text import md_block, md_inline, slugify, unique_slug
from pipeline.workbook import clean_value, read_workbook

SHEET_LINK = "https://docs.google.com/spreadsheets/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/edit"
UPLOAD_LINK = "https://docs.google.com/spreadsheets/d/1ir-As0rP0L-CCFZ9Y4n8gL9fUFuQHTi5/edit?rtpof=true&sd=true"


# ---- text ----------------------------------------------------------------

@pytest.mark.parametrize("title, slug", [
    ("Πρακτική Άσκηση", "praktiki-askisi"),
    ("Π.Σ. ΔΕΤ", "p-s-det"),
    ("Βήμα-Βήμα Erasmus+", "vima-vima-erasmus"),
    ("Κατάλογος Μαθημάτων", "katalogos-mathimaton"),
    ("???", "selida"),
])
def test_slugify(title, slug):
    assert slugify(title) == slug


def test_unique_slug_adds_numbers():
    used: set[str] = set()
    assert [unique_slug("Γενικά", used) for _ in range(3)] == ["genika", "genika-2", "genika-3"]


def test_markdown_is_escaped():
    assert md_inline("Τι είναι *αυτό*; <b>") == r"Τι είναι \*αυτό\*; \<b\>"
    assert md_block("1. πρώτο\n- δεύτερο") == "1\\. πρώτο  \n\\- δεύτερο"


# ---- cell values ---------------------------------------------------------

@pytest.mark.parametrize("value, text", [
    (8181.0, "8181"), (7.5, "7.5"), (None, ""), ("  -  ", ""), ("—", ""),
    ("γραμμή 1  \r\nγραμμή 2 ", "γραμμή 1\nγραμμή 2"),
    (datetime.datetime(2025, 2, 7), "07/02/2025"), (True, "ΝΑΙ"),
])
def test_clean_value(value, text):
    assert clean_value(value) == text


# ---- fetch ---------------------------------------------------------------

def test_file_id_and_addresses():
    assert file_id(UPLOAD_LINK) == "1ir-As0rP0L-CCFZ9Y4n8gL9fUFuQHTi5"
    assert download_urls(UPLOAD_LINK)[0].startswith("https://drive.google.com/uc?export=download&id=")
    assert download_urls(SHEET_LINK)[0].endswith("/export?format=xlsx")


def test_fetch_rejects_a_file_that_is_not_xlsx(tmp_path):
    fake = tmp_path / "fake.xlsx"
    fake.write_text("<html>Sign in</html>", encoding="utf-8")
    with pytest.raises(FetchError):
        fetch(str(fake), tmp_path / "out.xlsx")


# ---- workbook and converters ---------------------------------------------

@pytest.fixture
def sample_xlsx(tmp_path):
    wb = openpyxl.Workbook()
    cover = wb.active
    cover.title = "Εξώφυλλο"
    cover["A1"] = "Knowledge Management"

    qa = wb.create_sheet("Γραμματεία")
    qa.append(["ΘΕΜΑΤΟΛΟΓΙΑ", "ΕΡΩΤΗΣΗ", "ΑΠΑΝΤΗΣΗ", "ΣΧΟΛΙΑ", "Verified by..."])
    qa.append(["Ωράριο", "Πότε είναι ανοιχτή;", "Δευτέρα έως Παρασκευή", "-", "Γιάννης 2100000000"])
    qa.append([None, "Πού βρίσκεται;", "Κτίριο Α", None, None])
    qa.append(["Βεβαιώσεις", "Πώς παίρνω βεβαίωση;", "Από το e-grammateia", None, None])
    qa.append([None, "Πότε είναι ανοιχτή;", None, None, None])
    qa.merge_cells("A2:A3")
    qa["C4"].hyperlink = "https://e-grammateia.example.org"

    table = wb.create_sheet("Μαθήματα")
    table.append(["ΜΑΘΗΜΑΤΑ ΔΕΤ"])
    table.merge_cells("A1:C1")
    table.append(["ΚΩΔΙΚΟΣ", "ΤΙΤΛΟΣ", "ECTS"])
    table.append([8181.0, "Λογιστική", 6.0])
    table.append([8101.0, "Μαθηματικά I", "#REF!"])

    wb.create_sheet("_Σημειώσεις")["A1"] = "ιδιωτικό"
    hidden = wb.create_sheet("Κρυφή")
    hidden["A1"] = "κρυφό"
    hidden.sheet_state = "hidden"

    path = tmp_path / "sample.xlsx"
    wb.save(path)
    return path


def test_read_workbook_skips_cover_private_and_hidden_tabs(sample_xlsx):
    workbook = read_workbook(sample_xlsx)
    assert [t.name for t in workbook.tabs] == ["Γραμματεία", "Μαθήματα"]
    assert {name for name, _ in workbook.skipped} == {"Εξώφυλλο", "_Σημειώσεις", "Κρυφή"}


def test_title_row_above_header(sample_xlsx):
    tab = read_workbook(sample_xlsx).tabs[1]
    assert tab.title == "ΜΑΘΗΜΑΤΑ ΔΕΤ"
    assert tab.header == ["ΚΩΔΙΚΟΣ", "ΤΙΤΛΟΣ", "ECTS"]
    assert tab.rows[0].cells[0].text == "8181"


def test_qa_tab(sample_xlsx):
    problems = Problems()
    data = convert_tab(read_workbook(sample_xlsx).tabs[0], "FAQs", problems)
    assert data["kind"] == "qa"
    groups = {g["topic"]: g["items"] for g in data["groups"]}
    # The merged topic applies to both rows it covers.
    assert [i["question"]["text"] for i in groups["Ωράριο"]] == ["Πότε είναι ανοιχτή;", "Πού βρίσκεται;"]
    assert "comments" not in groups["Ωράριο"][0]  # "-" means nothing
    assert groups["Βεβαιώσεις"][0]["answer"]["link"] == "https://e-grammateia.example.org"
    # Who verified an answer (names, phone numbers) is never published.
    assert "2100000000" not in str(data)
    messages = [p.message for p in problems.items]
    assert any("Λείπει η απάντηση" in m for m in messages)
    assert any("Η ίδια ερώτηση" in m for m in messages)


def test_table_tab_reports_broken_formulas(sample_xlsx):
    problems = Problems()
    data = convert_tab(read_workbook(sample_xlsx).tabs[1], "Π.Σ.", problems)
    assert data["kind"] == "table"
    assert data["columns"] == ["ΚΩΔΙΚΟΣ", "ΤΙΤΛΟΣ", "ECTS"]
    assert [(p.tab, p.row) for p in problems.items] == [("Μαθήματα", 4)]
