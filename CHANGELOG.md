# Changelog

All notable changes to this project are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/), and the project adheres to
[Semantic Versioning](https://semver.org/). One entry is added on **every push**
(Claude Rule #5), and the version is bumped to match (Rule #3).

## [Unreleased]

---

## [0.2.1] - 2026-12-08

### Fixed
- The background's traces spread evenly from the top of the window to the bottom.
  Before, they could bunch up and leave a band empty.
- The background takes its size from its own box, the full window height, so a phone's
  address bar coming and going no longer changes it.

## [0.2.0] - 2026-12-08

### Changed
- The page wears the green theme of carrilloindustries.com (DECISIONS.md, ADR-005):
  - its colours, in light and dark;
  - Archivo for the name, IBM Plex Sans for text, and IBM Plex Mono for section labels,
    dates and code, from Google Fonts;
  - square corners and teal square bullets;
  - Now cards like the site's Engineering card.

### Added
- A background animation: circuit-board traces with signal pulses running along them,
  faint behind the reading column. It draws a still frame for readers who turn motion
  off, stops while the tab is hidden, and isn't printed.

## [0.1.2] - 2026-12-08

### Fixed
- Publishing: the workflow builds and deploys in two jobs. The deploy no longer looks
  for the page's upload before GitHub lists it, which failed the 0.1.1 run, and "Re-run
  failed jobs" re-runs only the deploy (PROBLEMS.md).

## [0.1.1] - 2026-12-08

### Added
- `.claude-rules.json` lists `TASKS.md` as content-only, so a push that changes only
  the task list needs no version bump or changelog entry (Claude Rules 0.15.0;
  DECISIONS.md, ADR-004).

### Changed
- `docs/editing-tasks.md` and `CLAUDE.md` say which pushes need a version bump and a
  changelog entry.

## [0.1.0] - 2026-12-08

### Added
- `TASKS.md`: the task list the page is built from, with example tasks to replace.
- `build.py`: builds `site/index.html` from `TASKS.md` using only the Python standard
  library, and warns, with the line number, about a date that doesn't exist.
- `template.html`: the page. Now shows its tasks as cards, where a date reads "since";
  Done is quieter, with ticks and dates; other sections are plain lists. Dark or light
  to match the reader's setting, laid out for phones too, with no JavaScript, and
  kept out of search engines.
- `.github/workflows/pages.yml`: tests, builds and publishes the page to GitHub Pages
  on every push to `main`.
- Tests for the parser and the page (`tests/`, standard-library `unittest`).
- Documentation in `docs/`, with its generated HTML in `docs/html/`.
