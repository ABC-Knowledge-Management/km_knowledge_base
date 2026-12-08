# 05 · Roadmap

Status: ✅ done · 🔄 in progress · ⬜ not started.

The order follows one idea: **get one thin slice working from Drive to the live website first**, then widen it. Every step ends with something people can see.

| # | Step | Who | Status |
|---|---|---|---|
| 0 | Vision, design, templates, findings written down | devs | ✅ |
| 1 | Thin slice on one computer: Q&A sheets → website | devs | 🔄 |
| 2 | Organization accounts and the index sheet | KM leader + devs | ⬜ |
| 3 | Thin slice live: the robot publishes from Drive | devs | ⬜ |
| 4 | KM team agrees on the templates | KM + devs | ⬜ |
| 5 | Remaining template kinds in the robot | devs | ⬜ |
| 6 | Standardise and correct the real files | KM (with dev help) | ⬜ |
| 7 | Connections: course ↔ questions, department pages, shared content | devs | ⬜ |
| 8 | Status page, failure isolation, alerts | devs | ⬜ |
| 9 | Guides: KM editor guide, maintainer guide, handover checklist | devs + KM leader | ⬜ |
| 10 | Test with real people | everyone | ⬜ |
| 11 | Handover to the next team | devs + KM leader | ⬜ |
| — | Later, optional: web grade calculator, "Publish now" button, English | next CS members | ⬜ |

---

### 0. Write it down ✅
Vision, design, templates and the findings from the current files, in `docs/`.

### 1. Thin slice on one computer 🔄
The pipeline reads the downloaded Q&A files (FAQs and Πρακτική Άσκηση), converts them, writes the pages, and Starlight builds a searchable website.
- Index read from a local CSV (`index.sample.csv`) that mimics the index sheet.
- Hyperlinks kept, cover and private tabs skipped, merged topics filled in.
- Tabs without questions shown as tables.
- Problems collected and shown on a status page.

**Done when:** `python -m pipeline` and `npm run build` produce a website where FAQs ΔΕΤ can be found by searching for a question.

**Progress (2026-12-08):** the pipeline downloads Π.Σ. ΔΕΤ from Drive (no API), converts its Q&A and table tabs, lists problems on the status page, and Starlight builds a searchable website. Remaining: add the FAQ files to the index.

### 2. Organization accounts and the index sheet
- One Google account owned by the organization (for example `abc.km@gmail.com`) owns the "Materials Knowledge Management" folder, or at least has edit access to it.
- One GitHub organization (free) owns the repository. The founding developers and the KM leader are owners.
- The index sheet "Κατάλογος" is created in Drive with the tabs "Αρχεία" and "Τμήματα".
- The folder is set to "Anyone with the link can view".

**Done when:** the KM leader can log in to both accounts and the index lists at least the Q&A files.

### 3. Thin slice live
- The workflow `.github/workflows/publish.yml` gets its hourly schedule (today it runs only on the "Run workflow" button).
- GitHub Pages is turned on for the repository.
- The robot runs hourly and on a button, reads the index from Drive, publishes the website and commits `data/`.

**Done when:** a question added to FAQs ΔΕΤ in Drive appears on the live website within an hour with nobody involved.

### 4. Agree on the templates
The KM team reviews [03 · Templates](03-templates.md). Devs prepare one example Google Sheet per template with real rows, drop-down lists and a `_Έλεγχοι` tab.

**Done when:** the KM team signs off the five templates and the example sheets are in Drive.

### 5. Remaining template kinds
Course catalogue, programme rules, steps, free tables, documents and tools (as links). One converter per kind, each with tests.

**Done when:** an example file of each kind appears correctly on the website.

### 6. Standardise and correct the real files
File by file, following [04 · Current files](04-current-files.md): unmerge, fill topics, split mixed tabs, move shared content to Γενικά, rename private tabs with `_`, fix broken values. Each file is added to the index when it is ready.

A helper script can do the mechanical part (unmerge and fill down) on a copy, so the KM team only reviews.

**Done when:** every file in the Drive tree is either in the index or deliberately left out (with a note).

### 7. Connections
- A department page that gathers everything about the department.
- A course page that shows its related questions and internship rules.
- Shared content (Γενικά) shown inside every department where it applies.
- Per-κατεύθυνση course lists built from the catalogue.

**Done when:** searching for a course code lands on a page with everything about that course.

### 8. Status page, failure isolation, alerts
- "Κατάσταση δεδομένων" page listing every problem with file, tab and row.
- A file that cannot be read keeps its last good version; the rest still publishes.
- GitHub emails the organization account when the robot fails.

**Done when:** a deliberately broken file does not stop the other files from updating, and its problem shows on the status page.

### 9. Guides
- **KM editor guide** (Greek, inside the Drive folder): how to add a question, a course, a file; how to read the status page.
- **Maintainer guide** (this repository): how the pipeline works, how to fix a failed run, how to add a column or a kind.
- **Handover checklist** ([07 · Handover](07-handover.md)).

**Done when:** each guide has been followed once by someone who did not write it.

### 10. Test with real people
One KM member edits without help; two or three members look for answers on the website, on their phones. Everything they stumble on goes back into steps 4, 7 or 9.

### 11. Handover
Train the next KM leader and CS member, transfer the accounts, agree for how long the founding developers stay reachable.

**Done when:** the next team publishes a change on its own.

### Later, optional
- **Web grade calculator**: a page that reads the course catalogue, so it never goes out of date (replaces the "Template Π.Σ." sheets). The earlier Spring Boot design in the ABC_Guides repository (`main` branch) has worked out the rules (prerequisite alternatives, one course counts for one cycle), which can be reused.
- **"Publish now" button** inside the index sheet (Google Apps Script).
- **English pages**, if the sheets get English columns.

## Decisions still open

- Hourly updates, or more or less often?
- Previous academic years: keep old Π.Σ. files with the year in the title, or a "Έτος" column?
- Which Google account and which GitHub organization name.
- Where the KM editor guide lives: a Google Doc in the Drive folder (recommended) or a page on the website.
