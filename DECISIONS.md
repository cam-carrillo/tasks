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

## ADR-005: The green theme of carrilloindustries.com, with its circuit-trace animation behind the page

- **Date:** 2026-12-08
- **Status:** accepted
- **Context:** Cam asked for the green theme of carrilloindustries.com, Cam's own site,
  and for an animation in the page's background. On that site the green theme is the
  Engineering card:
  - its palette, in light and dark sets of custom properties;
  - Archivo for headings, IBM Plex Sans for text, and IBM Plex Mono for small uppercase
    labels;
  - square corners and square teal bullets;
  - a canvas animation of circuit-board traces with signal pulses running along them
    (`assets/splash-fx.js`).
- **Decision:** `template.html` takes the site's palette (dark by default, light by the
  reader's setting), its fonts from Google Fonts, and its square shapes and mono labels;
  the Now cards look like the Engineering card. A canvas behind the page draws the same
  kind of traces and pulses, rewritten for a whole page:
  - the traces are drawn once per window size, and each frame only moves the pulses, at
    30 frames a second;
  - a CSS mask keeps it at full strength at the sides and at 30% behind the reading column;
  - it draws a still frame with `prefers-reduced-motion`, stops while the tab is hidden,
    and is left out of print.

  The Carrillo Industries name and logo are not on the page.
- **Rationale:** it's what Cam asked for, and the traces suit an electrical engineer's
  page. Rewriting the animation for a page background, rather than loading the site's
  script, keeps the page in one file and lets it pause, mask itself and cap its frame
  rate.
- **Alternatives considered:**
  - colours only: the theme is as much its type and shapes;
  - traces drawn as an SVG at build time, with the pulses moved by CSS: no JavaScript,
    but the traces can't be regenerated for each window size, and the fading tails
    can't be drawn;
  - loading `assets/splash-fx.js` from carrilloindustries.com: a dependency on another
    site, and written for a card, not a page.
- **Consequences:**
  - The page now has one inline script, so ADR-002's "no JavaScript" no longer holds.
    The page reads the same without it.
  - Each visit loads the fonts from Google Fonts, which sees the reader's IP address.
    Where they're blocked, system fonts stand in.
  - The script, like the rest of `template.html`, must not contain `$`, so it uses no
    template literals.
  - In light mode, small grey text uses `#586A6E`, a shade darker than the site's
    `#64767A`, for 4.6:1 contrast on the light ground.

## ADR-004: Task-list pushes need no version bump or changelog entry

- **Date:** 2026-12-08
- **Status:** accepted
- **Context:** Claude Rules 3 and 5 want every push to bump the version and add a
  changelog entry, and the pre-push hook enforced that for task-list edits too. Most
  pushes here change only `TASKS.md`, so the version would climb with every task
  moved, and the changelog would fill with task updates that git already records.
- **Decision:** `.claude-rules.json` lists `TASKS.md` under `content_only`, a setting
  added to Claude Rules for this in 0.15.0. A push that changes only `TASKS.md` skips
  the version and changelog checks; any other change in the push brings both back.
- **Rationale:** the version and the changelog describe the site (the builder, the
  template, the workflow), not the tasks. The rules stay in force for every change
  to the site itself.
- **Alternatives considered:** bumping and logging every push (noisy, and by hand two
  extra steps per task update); pushing task edits with `SKIP_PREPUSH_GUARD=1` (the
  hook's emergency bypass, which skips the docs check too and makes bypassing a
  habit); leaving the hook out of this repository (loses the checks on code changes).
- **Consequences:** the hook copied into this repository before Claude Rules 0.15.0
  didn't know the setting, so it was reinstalled with `install-hooks.py --force`. On
  another PC, pull Claude Rules 0.15.0 or later before installing this repository's
  hook. The history of `TASKS.md` is in git, not in `CHANGELOG.md`.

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
- **Status:** accepted; "no JavaScript" superseded by ADR-005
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
  goes in `TASKS.md`. The page is only as current as the file. Pushes follow Claude
  Rules 3–5, except those that change only `TASKS.md` (ADR-004).

---

<!-- Add new entries above this line. -->
