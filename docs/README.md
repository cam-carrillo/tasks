# Documentation

Markdown is the **source of truth** for this project's documentation (Claude
Rule #4). The dark-themed HTML under `docs/html/` is a generated build artifact:
never edit it by hand; regenerate it with the md2html tool.

## Contents

- [Editing the task list](editing-tasks.md): the format of `TASKS.md`, and how a
  change gets published.
- [How it works](architecture.md): from an edit to the published page, the files,
  the one-time publishing setup, and troubleshooting.
- [build.py](code/build.md): the builder's command line, data model, functions and
  the HTML it writes.

## Regenerate the HTML

```bash
python "C:/Claude Rules/tools/md2html/md2html.py" docs --all -o docs/html
```

The `pre-push` hook runs this on every push and blocks a push whose HTML was stale.

## Conventions

- One document per topic; keep files focused and cross-link with relative links.
- Document modules and public functions in `docs/code/` as they are written, not
  retroactively (Rule #1).
- Diagrams are generated with the BlockDiagram-Tool and embedded as SVG/PNG
  (Rule #7) rather than drawn in ASCII.
