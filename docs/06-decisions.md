# 06 · Decisions

Every important choice, with the reason and what was rejected. Add new decisions at the bottom; never delete old ones (mark them "replaced by #N" instead).

| # | Date | Decision | Why | Rejected |
|---|---|---|---|---|
| 1 | 2026-11 | **Google Sheets stay the place where content is edited** | The KM team already uses them; non-technical members can edit and even restructure them; free; history and sharing built in | Hand-edited JSON in GitHub (see #8); a CMS (see #4); Notion (see #3) |
| 2 | 2026-11 | **A generated static website** for reading | 50+ members need search and one page per topic; static files are free to host and cannot break at runtime | Reading the sheets directly (slow, scattered, the original problem) |
| 3 | 2026-11 | **Not Notion or Airtable** | No budget; free plans limit editors and members; data would live in a paid tool | — |
| 4 | 2026-11 | **Not Decap CMS or Sveltia CMS** | They edit files in a Git repository through forms. Every editor would need a GitHub account; sign-in needs an extra service; Sveltia was pre-1.0 and could not create pull requests. Google Sheets already gives the KM team a familiar editor | — |
| 5 | 2026-11 | **Astro Starlight** for the website | Mature, free, built-in search (Pagefind), Greek interface, generated menu, official GitHub Pages deployment | **MkDocs**: version 1.x is unmaintained and 2.0 drops plugins; Material for MkDocs is in maintenance mode. **Zensical**: promising successor, but alpha in 2026 with page generation and i18n still on its roadmap. **Docusaurus**: heavier, React-based |
| 6 | 2026-11 | **Keep the existing Drive files and folders; standardise them into five templates; add one index sheet** | The team knows the folder tree; one department's mistake cannot damage another's; the robot can read any number of files with the same layout | **One workbook for everything**: 40+ tabs, hard to navigate, one careless edit could damage everything |
| 7 | 2026-11 | **The robot downloads each sheet as .xlsx through the "anyone with the link" export address** | No API key, no secrets, all tabs in one download, hyperlinks kept | CSV export (loses links, one request per tab); Google Sheets API with a service account (more setup; keep for when privacy is needed) |
| 8 | 2026-11 | **Replace the JSON-in-Git plan on the `testing` branch of ABC_Guides** | It needed editors to use GitHub, branches and pull requests, which does not survive a yearly change of non-technical team. Its schema ideas and checks are reused inside the pipeline | — |
| 9 | 2026-11 | **Do not continue the Spring Boot + Next.js app on the `main` branch of ABC_Guides** for this purpose | It needs a paid server (Fly.io), Java and TypeScript skills every year, and its data was hand-converted. Too heavy to hand over. Its calculator rules are a useful reference for a future web calculator | — |
| 10 | 2026-11 | **The pipeline writes Markdown; Starlight only displays it** | All logic in one Python program; no custom website code; easy for a CS student | Astro components reading JSON directly (more powerful, but two languages to maintain) |
| 11 | 2026-11 | **A broken file keeps its last good version; the rest publishes** | One mistake must not block everyone else's updates | All-or-nothing publishing |
| 12 | 2026-11 | **Tabs starting with `_`, hidden tabs and cover or contents tabs are never published** | The KM team keeps notes, analysis and students' questions next to the content | A separate private folder (easy to forget) |
| 13 | 2026-11 | **Pinned versions: Astro 7.4.10, Starlight 0.42.10, openpyxl 3.1.5** | Nothing changes by surprise; updates are a planned yearly task. Chosen as the newest releases at least two weeks old | Floating versions |
| 14 | 2026-11 | **Documentation in English, website and KM editor guide in Greek** | The code and its comments are in English like the rest of the repository; readers and editors are Greek speakers | — |
