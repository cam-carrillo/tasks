# Design Decisions

A lightweight decision log (ADR-style) capturing non-obvious design choices as
the project progresses (Claude Rule #6). Each decision is also mirrored to
Claude's persistent memory so it survives across sessions. Newest at the top.

Each entry uses this shape:

---

## ADR-000: <decision title>

- **Date:** YYYY-MM-DD
- **Status:** proposed | accepted | superseded by ADR-XXX
- **Context:** the forces at play — the problem, constraints, requirements.
- **Decision:** what we chose to do.
- **Rationale:** why this option over the others.
- **Alternatives considered:** what we rejected, and why.
- **Consequences:** trade-offs, follow-ups, things to watch.

---

## ADR-003: A public repository, with the page kept out of search engines

- **Date:** 2026-12-08
- **Status:** accepted
- **Context:** Cam chose a page that anyone with the link can read, and first asked for
  a private repository so that only the page would be public. GitHub refused to turn
  on Pages for the private repository: "Your current plan does not support GitHub
  Pages for this repository" (the account is on the free plan).
- **Decision:** `cam-carrillo/tasks` is public, and the page is published from it at
  https://cam-carrillo.github.io/tasks/. The page carries
  `<meta name="robots" content="noindex, nofollow">`.
- **Rationale:** Cam's choice among the three ways forward; it needs nothing beyond
  the free plan and keeps one repository.
- **Alternatives considered:** GitHub Pro, at $4 a month, to publish from the private
  repository; keeping the source private and having its workflow force-push only the
  built page to a second, public repository (`cam-carrillo.github.io`), using a deploy
  key.
- **Consequences:** `TASKS.md` and every past version of it can be read on GitHub, and
  the repository is listed on Cam's profile. Search engines may index the repository
  even though the page asks them not to. If the history ever needs to be private,
  either alternative above still works: move to Pro and make the repository private,
  or split the source from the page.

## ADR-002: A small purpose-built parser, standard library only, no JavaScript

- **Date:** 2026-12-08
- **Status:** accepted
- **Context:** the task file has to be easy to edit by hand and by Claude Code, read
  well as a list when viewed on GitHub, and build in GitHub Actions with nothing to
  install. The page has to show readers how current it is.
- **Decision:** `TASKS.md` uses a small Markdown subset: headings, bullets, indented
  notes, leading ISO dates, checkboxes, and inline bold, italic, code and links.
  `build.py` parses it with regular expressions and fills `template.html` with
  `string.Template`. The page is one HTML file with inline CSS and no JavaScript. Its
  "Updated" date is the last commit that changed `TASKS.md`; the workflow checks out
  the full history so that `git log` can find it.
- **Rationale:** a general Markdown library would accept more than the page can lay
  out, and would need installing in CI. YAML or TOML are less pleasant to edit and
  don't read as a list on GitHub. A page without JavaScript has nothing to break and
  loads at once.
- **Alternatives considered:** Python-Markdown or markdown-it (a dependency, and less
  control over the layout); YAML or TOML data files; Jekyll, GitHub Pages' built-in
  builder (needs no workflow file, but is Ruby, can't be previewed on this PC, and
  gives less control); the Claude Rules md2html tool (not available in CI, and its
  look is for documents).
- **Consequences:** Markdown outside the subset, such as tables, images or deeper
  nesting, shows as plain text. `template.html` may use `$` only for its placeholders
  (PROBLEMS.md, 2026-12-08). A design-only change doesn't move the "Updated" date,
  which is intended.

## ADR-001: Cam's own static website on GitHub Pages, with TASKS.md as its only source

- **Date:** 2026-12-08
- **Status:** accepted
- **Context:** Cam wants people at the company to be able to see their task list and
  what they're working on. Cam's issues are in Jira, and a page fed from Jira was the
  first idea; Cam chose not to use Jira and asked for a website of their own. Cam's
  choices: anyone with the link can read it; it is updated by editing a file and
  pushing; it starts empty.
- **Decision:** a static site in the repository `cam-carrillo/tasks`. `TASKS.md`
  (Markdown) is built into one HTML page by `build.py` and published to GitHub Pages
  by GitHub Actions on every push to `main`.
- **Rationale:** no server, database or account beyond GitHub, and no cost. Every
  change is in git history. Claude Code can make an update when asked. It fits the
  tools Cam already uses: Python, Markdown and git.
- **Alternatives considered:** a Jira dashboard, or a page fed from Jira (Cam doesn't
  want Jira as the source); a page on claude.ai (readers would need Claude accounts in
  the organization, and it isn't Cam's own site); a static host behind a company-email
  login, such as Cloudflare Pages with Access (more setup, where Cam chose a public
  link); a web app with an edit form (a backend and database to host and maintain);
  a company server or intranet (needs IT).
- **Consequences:** anyone with the link can read the page, so nothing confidential
  goes in `TASKS.md`. The page is only as current as the file. Each push still
  follows Claude Rules 3–5, task-only pushes included.

---

<!-- Add new entries above this line. -->
