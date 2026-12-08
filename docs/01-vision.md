# 01 · Vision

## The problem

The KM team collects knowledge that students and members need: study programmes, courses, internship rules, Erasmus steps, secretariat details and many frequently asked questions. Today this lives in **about 40 separate spreadsheets** in a Google Drive folder ("Materials Knowledge Management"), organised by department (ΔΕΟΣ, ΔΕΤ, ΛΟΧΡΗ, Μ&Ε, ΟΔΕ, ΟΕ, Πληροφορική, Στατιστική) and a general section (Γενικά).

This causes four problems:

1. **Finding an answer is slow.** To answer one question about one course, a member has to know which file to open, open several files and search each one.
2. **The same content is copied in many places.** For example the questions about cancelling a grade are word for word the same in three department files, and the general internship questions repeat in every department. When a rule changes, every copy has to be found and fixed.
3. **Spreadsheets hide mistakes.** Merged cells, broken formulas (`#REF!`, `#DIV/0!`) and values that Excel silently turned into dates go unnoticed.
4. **Nothing is checked.** A missing answer or a wrong course code is only found when someone needs it.

## The goal

**One website where any member finds any answer in seconds, kept up to date by the KM team with the spreadsheets they already use.**

- **Read:** one search box over everything. One page per department, per course, per topic. Related things are linked (a course page shows its related questions).
- **Edit:** the KM team keeps editing Google Sheets. No code, no new tool to learn.
- **Automatic:** a change in a sheet appears on the website within an hour, with no developer involved.
- **Checked:** the robot points out mistakes in plain Greek, naming the file, the tab and the row.
- **Free:** $0 per year.

## Who it is for

| Who | How many | What they do | What they know |
|---|---|---|---|
| Members of the organization | 50+ | Read and search the website | Nothing technical needed |
| KM team | a few | Edit the sheets, keep them correct | Spreadsheets. Two members study business, one statistics |
| CS member of the KM team | usually one per year | Keeps the robot and website running, makes changes | Some programming; experience varies |
| Founding developers (2026–27) | 2 | Build everything, write the guides, train the next team | Experienced. Available for a while after they leave |

## The hard constraint: the whole team changes every year

Every year every KM member and the leader leave. So:

- **Routine work must never need code.** Adding, changing or removing content, adding a column, adding a new file: all in Google Sheets.
- **The code must be small, mainstream and well documented**, so a CS student with average experience can understand it in an afternoon.
- **Failures must never take the website down.** If something breaks, the website keeps showing the last good version until someone fixes it.
- **Accounts belong to the organization, never to a person.** Ownership is handed over every year with a checklist.
- **Everything is written down where the next team will look**: the editor guide inside the Drive folder, the technical guide in this repository.

## Principles (use them to settle any disagreement)

1. **Sustainability beats sophistication.** If a feature would need a developer every year to keep it alive, leave it out or make it optional.
2. **The sheets are the single source of truth.** The website is always generated from them. Nobody edits the website directly.
3. **One fact, one place.** Shared content is written once and shown wherever it is needed.
4. **Plain language everywhere.** Error messages, guides and the website speak to people who are not technical.
5. **$0.** Only free services. If something starts costing money, find another way.

## Not in scope (for now)

- Logging in, private pages or different access levels. The content may be read by anyone with the link.
- A chatbot or AI answers.
- Editing through the website. Editing happens in Google Sheets only.
- Interactive tools (the grade calculators, the Erasmus budget planner). The website links to them as "make your own copy" sheets. A web version may come later (see the roadmap).
- Content in English. The website is in Greek. English can be added later if the sheets have it.

## What "done" looks like

- A member finds the answer to a common question in under a minute, from a phone.
- A KM member adds a question to a sheet and sees it on the website within an hour, without asking anyone.
- A new CS member fixes a deliberately broken update using only the maintainer guide.
- After the first handover, the next team runs the website for a full year without the founding developers.
