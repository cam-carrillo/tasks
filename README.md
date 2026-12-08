# tasks

Cam Carrillo's task list as a small website: what I'm working on now, what's
next, and what I've finished lately.

**Page:** https://cam-carrillo.github.io/tasks/ — public to anyone with the link,
and kept out of search engines.

## Updating it

1. Edit [`TASKS.md`](TASKS.md). Its format is in
   [docs/editing-tasks.md](docs/editing-tasks.md).
2. Commit and push to `main`. GitHub Actions tests, builds and publishes the page,
   usually within a minute.

Or, in Claude Code in this folder, say what changed: "move the inspection test to
Done", "add the fab order to Waiting on".

## Previewing it

```bash
python build.py
```

writes `site/index.html`; open it in a browser.

## Files

| File | What it is |
|---|---|
| `TASKS.md` | The task list. The only file an update touches. |
| `build.py` | Builds `site/index.html` from `TASKS.md`, with the Python standard library only. |
| `template.html` | The page's HTML, CSS and background animation, in the green theme of carrilloindustries.com. |
| `tests/` | Tests for `build.py`: `python -m unittest discover -s tests`. |
| `.github/workflows/pages.yml` | Tests, builds and publishes the page on every push to `main`. |
| `docs/` | Documentation. `docs/html/` is generated from it. |

The version is in `VERSION`, changes in `CHANGELOG.md`, design decisions in
`DECISIONS.md`, and problems solved along the way in `PROBLEMS.md`.
