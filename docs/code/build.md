# build.py

Builds `site/index.html` from `TASKS.md`. Python 3.9 or later, standard library only,
so the publishing workflow installs nothing.

## Command line

```bash
python build.py [--source TASKS.md] [--out site]
```

| Option | Default | Meaning |
|---|---|---|
| `--source` | `TASKS.md` beside `build.py` | The task list to read. |
| `--out` | `site` beside `build.py` | The folder to write `index.html` in; it is created if missing. |

It prints the file it wrote, how many sections and tasks it read, and the "Updated"
time. A line it couldn't use as written, such as a date that doesn't exist, gives a
`warning:` line on stderr, with the line number. Warnings don't stop the build.

## Data model

| Class | Fields |
|---|---|
| `Page` | `name` (the first `#` heading), `intro` (paragraphs under it), `sections`, `warnings` |
| `Section` | `title`, `intro` (paragraphs under the heading), `tasks`; `kind` is `"now"`, `"done"` or `"list"`, from the title (`NOW_TITLES`, `DONE_TITLES`) |
| `Task` | `text` (inline Markdown), `when` (a `date` or `None`), `checked`, `notes` (inline Markdown) |

## Functions

| Function | What it does |
|---|---|
| `parse(text) -> Page` | Reads the text of `TASKS.md`. Comments are blanked out first, keeping their line breaks so warnings name the right line. Bullets indented two or more spaces under a task are its notes; an indented line without a bullet joins the task or note above it; bullets before any `##` heading go in a section called "Tasks". |
| `inline(text) -> str` | HTML for one line of Markdown: `` `code` ``, `[links](url)`, bare `http(s)://` addresses, `**bold**`, `*italic*` and `_italic_`. Everything else is escaped. Only `http://`, `https://` and `mailto:` links are made; links open in a new tab with `rel="noopener noreferrer"`. |
| `plain(text) -> str` | The words of a line without its markup, for the page's `description` meta tag. |
| `short_date(when, year) -> str` | `Dec 8`, or `Dec 8, 2025` when the year differs from `year`. |
| `initials(name) -> str` | The first letters of the first and last words of the name, for the circle beside it. |
| `render(page, updated, template) -> str` | The whole page: fills the placeholders in `template.html`. |
| `last_updated(source) -> datetime` | The time of the last commit that changed the file, or the file's own time while it has changes that aren't committed. |
| `build(source, out) -> (Page, datetime)` | Reads `source`, writes `out/index.html`, and returns what it read and its "Updated" time. |
| `main(argv) -> int` | The command line above. |

## The template's placeholders

`build.py` fills `template.html` with Python's `string.Template`, which reads every
`$word` as a placeholder. The template uses these, and no other `$` anywhere, comments
and the background animation's script included, so the script uses no template
literals:

| Placeholder | Filled with |
|---|---|
| `$title` | `<name> — what I'm working on` |
| `$description` | The introduction's first paragraph as plain text, or the title |
| `$name`, `$initials` | The name and its initials |
| `$intro` | The introduction's paragraphs, as `<p class="intro">` |
| `$updated_iso`, `$updated` | The "Updated" time, as ISO 8601 and as `Dec 8, 2026` |
| `$sections` | The sections' HTML |

## The HTML it writes for sections

```html
<section class="section section-now" id="now">       <!-- section-now, section-done or section-list -->
<h2><span class="live"></span>Now <span class="count">2</span></h2>
<p class="section-intro">...</p>                     <!-- one per paragraph under the heading -->
<ul class="tasks">
<li class="task is-checked">                         <!-- is-checked only for [x] -->
  <time class="date" datetime="2026-12-01">since Dec 1</time>   <!-- only with a date -->
  <div class="body"><span class="title">...</span><ul class="notes"><li>...</li></ul></div>
</li>
</ul>
</section>
```

A section with no tasks has `<p class="empty">Nothing here right now.</p>` in place of
the list. Section ids come from the titles, with `-2`, `-3` added to repeats, so a link
to `#next` opens at that section.

## Tests

`tests/test_build.py`, standard-library `unittest`:

```bash
python -m unittest discover -s tests -v
```

They cover the parser (sections, notes, dates, checkboxes, comments, numbered items),
inline Markdown (escaping, links, unsafe links, bare URLs) and the page built from the
real `template.html`. The publishing workflow runs them before every build.
