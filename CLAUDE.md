# tasks

This project follows the shared Claude Rules:

@C:/Claude\ Rules/CLAUDE.md

## Project-specific notes

This repository is Cam's task-list website. `TASKS.md` is its only content;
`build.py` turns it into `site/index.html` with `template.html`, and
`.github/workflows/pages.yml` tests, builds and publishes it to GitHub Pages on
every push to `main`. See `docs/architecture.md`.

- **Updating tasks on request** ("add X to Next", "move Y to Done"): edit `TASKS.md`
  only, in the format of `docs/editing-tasks.md`. A finished task moves to `## Done`
  with that day's date first (`- 2026-12-08 ...`), newest at the top. Run
  `python build.py`, which must print no warnings, then commit and push.
- **The page and this repository are public**: anyone can read `TASKS.md` and its
  history on GitHub (DECISIONS.md, ADR-003). Keep confidential detail out of it:
  customer names, anything under NDA, personal matters, credentials. Ask when unsure.
- **No Jira.** Cam chose not to feed this site from Jira (2026-12-08). Don't add a
  Jira import or sync unless asked.
- **Design changes** go in `template.html` and `build.py`. The look is the green theme
  of carrilloindustries.com, Cam's own site (DECISIONS.md, ADR-005); keep it unless
  asked, and keep that site's name and logo off the page. `template.html` may use `$`
  only for the builder's placeholders, so its script uses no template literals. Before
  pushing, run
  `python -m unittest discover -s tests` and `python build.py`, and check the page at
  desktop and phone widths (PROBLEMS.md has the headless Edge method).
- **Pushes:** one that changes only `TASKS.md` needs no version bump and no
  changelog entry, because `.claude-rules.json` lists it under `content_only`
  (DECISIONS.md, ADR-004). Any other push follows Rules 3–5 (version bump,
  changelog entry, docs HTML), as the pre-push hook enforces.
