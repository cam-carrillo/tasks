# Problem Catalog

A running log of every non-trivial problem overcome on this project (Claude Rule
#2). Before debugging something new, search this file — we may have solved it
before. Newest entries at the top.

Each entry uses this shape:

---

## YYYY-MM-DD — <short title>

- **Symptom:** what was observed (error text, wrong behavior, failing test).
- **Context:** where it happened (file, command, environment).
- **Root cause:** the actual underlying reason, once understood.
- **Resolution:** what fixed it (link commit / PR if relevant).
- **Prevention:** how we avoid a recurrence (guardrail, test, doc, rule).

---

## 2026-12-08 — Headless Edge screenshots come out dark, and no narrower than about 500 px

- **Symptom:** a screenshot taken with `--window-size=400,1500` showed the page cut off
  at the right edge, with the introduction wrapped as if the page were wider. A
  screenshot meant to show the light theme came out dark.
- **Context:** checking the page's look with
  `msedge --headless=new --screenshot=out.png --window-size=W,H file:///.../index.html`
  on the work PC.
- **Root cause:** headless Edge appears to keep a minimum window width of about 500 px:
  it laid the page out at that width and cropped the image to 400 px. It also reports
  `prefers-color-scheme` from Windows, which is set to dark there.
- **Resolution:** for phone widths, screenshot a small page that holds `index.html` in a
  375 px wide `<iframe>`. For the light theme, screenshot a copy of the page with
  `@media (prefers-color-scheme: light)` changed to `@media all`.
- **Prevention:** this entry; `docs/architecture.md` points to it.

## 2026-12-08 — A `$` in template.html breaks the build

- **Symptom:** `python build.py` and the two tests that render a page failed with
  `KeyError: 'names'`, raised from `string.Template.substitute`.
- **Context:** `template.html`, while writing its CSS comments.
- **Root cause:** `build.py` fills `template.html` with `string.Template`, which reads
  every `$word` as a placeholder. A comment said "build.py fills the $names".
- **Resolution:** reworded the comment, so that the template has no `$` outside its
  eight placeholders.
- **Prevention:** the tests render the real template, so a stray `$` fails the
  workflow before anything is published; `docs/code/build.md` lists the placeholders
  and says no other `$` may appear.

---

<!-- Add new entries above this line. -->
