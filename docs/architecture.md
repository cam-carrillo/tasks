# How it works

The site is one static page, built from `TASKS.md` and published by GitHub. It has
no server or database. One small script in the page draws the background
animation, and the page reads the same without it.

## From an edit to the published page

1. `TASKS.md` changes, and the change reaches `main` on GitHub: a push, or a commit
   made on github.com.
2. The workflow [`.github/workflows/pages.yml`](../.github/workflows/pages.yml) runs.
   Its `build` job checks out the repository with its whole history, runs the tests
   in `tests/`, then runs `python3 build.py --out site`.
3. [`build.py`](code/build.md) reads `TASKS.md`, fills `template.html`, and writes
   `site/index.html`: one file with its CSS and script inline. The only other thing
   it loads is its fonts, from Google Fonts.
4. The `build` job uploads `site/`. Once it has finished, the `deploy` job has
   GitHub Pages publish it at https://cam-carrillo.github.io/tasks/, usually within a
   minute of the push.

A failing test or build stops the run before step 4, so the page keeps its last
good version. Each run is listed under the repository's Actions tab.

## Files

| File | What it is |
|---|---|
| `TASKS.md` | The task list: the page's only content ([format](editing-tasks.md)). |
| `build.py` | The builder ([reference](code/build.md)). Python 3.9 or later, standard library only. |
| `template.html` | The page's HTML, CSS and background animation, with `$` placeholders that `build.py` fills. |
| `tests/test_build.py` | Tests for the builder, run locally and by the workflow. |
| `.github/workflows/pages.yml` | Test, build and publish on every push to `main`, or by hand from the Actions tab. |
| `site/` | The built page. Not committed: the workflow builds its own. |

## Who can see it

- **The page:** anyone with its link. Its `<meta name="robots" content="noindex, nofollow">`
  asks search engines not to list it. That keeps it out of search results; it isn't
  access control.
- **The repository:** public, so `TASKS.md` and every past version of it can be read on
  GitHub, and the repository is listed on Cam's profile. GitHub's free plan doesn't
  publish Pages from a private repository (DECISIONS.md, ADR-003).

## The look

The page wears the green theme of carrilloindustries.com (DECISIONS.md, ADR-005):

- its colours, dark or light to match each reader's system setting;
- Archivo for the name, IBM Plex Sans for text, and IBM Plex Mono for section labels,
  dates and code, from Google Fonts;
- square corners and teal square bullets, with Now cards like the site's Engineering card;
- circuit-board traces with signal pulses running along them, behind the page: full
  strength at the sides, faint behind the text.

The animation draws one still frame for readers whose system asks for less motion. It
stops while the tab is hidden and isn't printed. The layout works at phone widths as
well as on a desktop.

## Publishing setup (done once)

- The GitHub repository `cam-carrillo/tasks`, with `main` as its only branch.
- Pages set to deploy from GitHub Actions: Settings > Pages > Source, or
  `gh api -X POST repos/cam-carrillo/tasks/pages -f build_type=workflow`.
- Pushing a workflow file needs credentials with GitHub's `workflow` scope. On the work
  PC git pushes through Git Credential Manager, which has it. The gh CLI's token there
  doesn't, so workflow files are changed with git, not through `gh api`.

## Previewing locally

`python build.py` writes `site/index.html`. While `TASKS.md` has changes that aren't
committed, "Updated" shows the file's own time; once committed, the time of its last
commit, as on the published page.

## Troubleshooting

- **The page didn't change after a push:** open the repository's Actions tab, then the
  failed run, to see which step failed. A "Set up Pages" failure that says
  `Get Pages site failed` means Pages isn't set to deploy from GitHub Actions.
- **The `deploy` job failed:** use "Re-run failed jobs", which re-runs only that job,
  or start a fresh run with "Run workflow". "Re-run all jobs" uploads a second copy
  of the page into the same run, which the deploy step refuses. See
  [PROBLEMS.md](../PROBLEMS.md).
- **A task shows its date as text:** the date doesn't exist; `build.py` printed a
  warning with the line number.
- **The background doesn't move:** the reader's system asks for reduced motion, or
  JavaScript is off. Either way the page reads the same.
- **The fonts look plain:** Google Fonts is blocked or slow on that network, and system
  fonts stand in.
- **The build fails with `KeyError` or `Invalid placeholder`:** `template.html` has a
  `$` that isn't one of the builder's placeholders. See
  [PROBLEMS.md](../PROBLEMS.md).
- **Checking the look with headless Edge:** it lays pages out no narrower than about
  500 px and follows Windows' dark setting. [PROBLEMS.md](../PROBLEMS.md) has the
  workaround.
