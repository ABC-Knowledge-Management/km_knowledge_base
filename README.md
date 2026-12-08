# ABC Knowledge Base

The Knowledge Management (KM) team of ABC keeps its material in Google Sheets on Google Drive. This project turns those sheets into **one searchable website** for the whole organization, automatically, at no cost.

- **KM members** keep editing Google Sheets, as they do today. They never touch code.
- **Everyone in the organization** reads the website: one search box, one page per topic, everything about a department in one place.
- **A robot** (GitHub Actions) copies the sheets every hour, checks them and rebuilds the website.

> **Status:** early development. The design is agreed. The first working slice runs on one computer: one Drive file (Π.Σ. ΔΕΤ) to a searchable website. See the [roadmap](docs/05-roadmap.md).

## Read in this order

| Document | For whom | What it answers |
|---|---|---|
| [01 · Vision](docs/01-vision.md) | everyone | Why this exists, who it is for, what "done" looks like |
| [02 · Design](docs/02-design.md) | everyone, then the CS member | How Drive, the robot and the website fit together |
| [03 · Templates](docs/03-templates.md) | KM team | How each kind of sheet must look so the robot can read it |
| [04 · Current files](docs/04-current-files.md) | KM team | What we found in today's files and what to fix |
| [05 · Roadmap](docs/05-roadmap.md) | everyone | The steps, their status and when each is done |
| [06 · Decisions](docs/06-decisions.md) | the CS member | What was chosen, what was rejected, and why |
| [07 · Handover](docs/07-handover.md) | KM leader | How the project survives the yearly change of team |
| [Maintainer guide](docs/maintainer-guide.md) | the CS member | How to run, change and fix the code |

## Folder layout

```
km_knowledge_base/
  README.md            this file
  docs/                vision, design, templates, roadmap, decisions, guides
  pipeline/            Python: fetch the sheets, convert, check, write the pages
  site/                the website (Astro Starlight). Its pages are generated, never edited by hand
  data/                clean copy of the data, written by the robot (history and backup)
  index.sample.csv     a local stand-in for the index sheet's "Αρχεία" tab, used while developing
  departments.sample.csv  a local stand-in for its "Τμήματα" tab
  .github/workflows/   the robot's workflow (publish.yml). For now it runs only on the "Run workflow" button
  pyproject.toml       Python dependencies (managed with uv), pinned in uv.lock
```

Not in git: `downloads/` (the downloaded sheets), `site/src/content/docs/` and `site/src/generated/` (generated on every run).

## Quick start (developers)

Requires [uv](https://docs.astral.sh/uv/) and Node.js 22+.

```
uv sync                           installs Python and the dependencies into .venv
uv run python -m pipeline         downloads the files in index.sample.csv and writes the pages
uv run pytest                     runs the automatic tests
cd site
npm install
npm run dev                       opens the website on http://localhost:4321
```

`npm run build` makes the final website in `site/dist/`. Search only works there: run `npm run preview` to open it.

Details, and what to do when something fails, are in the [maintainer guide](docs/maintainer-guide.md).
