# 02 · Design

How Google Drive, the robot and the website fit together. The first half is for everyone. Sections 6 to 10 are for the CS member.

## 1. The three parts

```
 GOOGLE DRIVE                     GITHUB ACTIONS (the robot)                    THE WEBSITE
 where KM edits                   runs every hour, or on a button               where everyone reads
 ───────────────                  ─────────────────────────────                 ────────────────────
 Index sheet ("Κατάλογος") ──┐
 FAQs ΔΕΤ                    │    1. FETCH     download every file in the index
 Π.Σ. ΟΔΕ                    ├──► 2. CONVERT   turn each sheet into clean data     ──►  GitHub Pages
 Πρακτική Άσκηση ΔΕΤ         │    3. CHECK     find mistakes; skip a broken file         (free, public link)
 Βήμα-Βήμα Erasmus+  …       │    4. GENERATE  write one page per topic
                           ──┘    5. BUILD     Starlight makes the website + search
                                  6. SAVE      keep a copy of the clean data
```

| Part | What it is | Who touches it | Skill needed |
|---|---|---|---|
| **Google Drive** | The existing folder of Google Sheets, plus one index sheet | KM team, every week | Spreadsheets |
| **The robot** | A list of steps that GitHub runs for free on its own computers | Nobody, day to day. The CS member when it fails | Basic Python and GitHub |
| **The website** | Static pages built by Starlight, hosted free on GitHub Pages | Nobody. It is generated | — |

There is **no live connection** between Drive and the website. The robot takes a snapshot of Drive and rebuilds the whole website from it. The website is plain files: fast, free, and it cannot break while people are reading it.

## 2. How the robot reads Google Drive

**The connection is a sharing setting.** The "Materials Knowledge Management" folder is set to **"Anyone with the link can view"**. Every file in it inherits that. Any Google Sheet shared this way can be downloaded with a plain address, with no password and no API key:

```
https://docs.google.com/spreadsheets/d/<FILE_ID>/export?format=xlsx
```

The robot downloads each file **as .xlsx** because:

- one download gives **all tabs** of the file,
- **links are kept** (many answers are links, such as "Γραμματεία"; a CSV would keep only the visible word),
- the same code can read the files the KM team downloads by hand.

**How the robot knows which files exist: the index sheet.** One Google Sheet, at a fixed address written once in the robot's settings, lists every file to publish (see [03 · Templates](03-templates.md#the-index-sheet)). The KM team pastes a file's normal link; the robot takes the ID from it. Setting "Δημοσίευση" to ΟΧΙ hides a file without deleting it.

**Uploaded Excel files** (a `.xlsx` put in Drive and not converted; its link contains `rtpof=true`) are downloaded from another address, `https://drive.google.com/uc?export=download&id=<FILE_ID>`. The robot tries both addresses and checks that what it got is really an .xlsx file (a file that is not shared returns a Google sign-in page instead).

**Word and PDF files** are not converted. The website shows them as links that open them in Drive.

**If the content must become private later**, the robot can log in as a free Google "service account" that the folder is shared with. Only the fetch step changes.

## 3. What the robot does with a file

1. **Fetch.** Download the file (or read a local file while developing).
2. **Convert.** Read every tab and turn its rows into clean data. Skip cover and contents tabs, hidden tabs and tabs whose name starts with `_` (private working tabs). Trim spaces, turn `8181.0` into `8181`, keep links.
3. **Check.** Required columns present, no empty answers, no duplicate questions, course codes that exist. Each problem is written in plain Greek with the file, tab and row.
4. **Generate.** Join the data (for example: the shared internship answers plus the department's own) and write one Markdown page per department, course, topic and guide.
5. **Build.** Starlight turns the pages into the website: menu, search, phone layout.
6. **Save.** Commit the clean data (JSON) to the repository. This gives a history of every change and a backup that does not depend on Drive.

## 4. When something is wrong

| What happens | What the robot does | What people see |
|---|---|---|
| A sheet has a small problem (an empty answer) | Publishes the rest of the file and lists the problem | A "Κατάσταση δεδομένων" page on the website lists all problems |
| A file cannot be read at all (wrong link, a required column renamed) | Skips that file and keeps **its last good version** | The rest of the website updates. The status page names the file |
| The robot itself fails (a bug, GitHub is down) | Stops before publishing | The website keeps the last good version. GitHub emails the organization account |

The website never goes blank because of a mistake in the data.

## 5. The website

Built with **Starlight**, a free and widely used tool for documentation websites. It gives us, with no extra code:

- a menu on the left that mirrors the Drive folders (Τμήματα, Γενικά),
- **search over every page** (Pagefind, which runs in the reader's browser and costs nothing),
- pages that work on phones, light and dark mode.

Planned pages:

```
/                                    home: what is here, search, departments
/tmimata/det/                        everything about ΔΕΤ on one page
/tmimata/det/faq/grammateia/         one page per Q&A file, grouped by topic
/tmimata/det/mathimata/8101/         one page per course (from the course catalogue)
/tmimata/det/praktiki/               internship: shared answers + ΔΕΤ's own
/genika/akadimaikes-diadikasies/     step-by-step guides
/genika/erasmus/
/katastasi/                          data status: problems found by the robot
```

## 6. Why the pages are generated as Markdown (for the CS member)

All the logic lives in **one Python program** (`pipeline/`). It writes plain Markdown files into `site/src/content/docs/`. Starlight only displays them. So:

- the website side has **no custom code**: a configuration file and generated pages,
- to change how a page looks, you change one Python function,
- Python is the language most CS students know.

Links between things (a course and its questions, a department and its files) are made in Python before the pages are written.

## 7. Repository layout

```
km_knowledge_base/
  pipeline/
    __main__.py        runs all steps: python -m pipeline --index <csv or Google Sheets link>
    index.py           reads the index sheet
    fetch.py           downloads files (Google Sheets export, or local paths)
    workbook.py        reads .xlsx: tabs, headers, links, merged cells
    kinds/qa.py        one converter per template kind (qa, catalogue, steps, table…)
    checks.py          collects problems in plain Greek
    generate.py        writes Markdown pages and the menu
    text.py            Greek-to-Latin slugs, Markdown escaping
    tests/             automatic tests
  site/                Starlight project: astro.config.mjs, package.json
    src/content/docs/  GENERATED. Never edit by hand
  data/                clean JSON, one file per sheet, committed by the robot
  .github/workflows/publish.yml   the robot's steps (for now only on the "Run workflow" button)
```

## 8. The robot's schedule

One GitHub Actions workflow:

- **When:** every hour, plus a "Run workflow" button. Later, a "Publish now" button inside the index sheet (a small Google Apps Script) can trigger it.
- **Steps:** set up Python and Node, run the pipeline, build the site, deploy to GitHub Pages, commit `data/` if it changed.
- **Cost:** free for public repositories.

## 9. Technology and versions

| Piece | Choice | Why |
|---|---|---|
| Data entry | Google Sheets | Already used by the KM team. Free. History, sharing, drop-down lists |
| Robot | GitHub Actions | Free for public repositories, no server to maintain |
| Conversion | Python 3.11+ with `openpyxl` | Simple, widely known, reads .xlsx with links |
| Website | Astro 7.4 + Starlight 0.42 | Mature documentation tool with built-in search and Greek support |
| Hosting | GitHub Pages | Free, built into GitHub |

All versions are **pinned** so nothing changes by surprise. Updating them is a planned yearly task for the CS member, not something that happens on its own.

## 10. Security and privacy

- Everything published is public to anyone with the link. That is accepted.
- **Do not publish personal data that is not already public.** Phone numbers of staff, students' own questions and internal notes stay in private tabs (`_` prefix) or in files marked ΟΧΙ.
- "Anyone with the link can view" on the Drive folder means the raw sheets are public too, including private tabs. If that becomes a problem, switch to a service account (section 2) and make the folder private.
- No secrets are needed while the folder is shared by link.
