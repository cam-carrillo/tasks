# Editing the task list

`TASKS.md` is the website. Change it, get the change onto `main` on GitHub, and the
page rebuilds itself, usually within a minute. No other file changes for a task
update.

## An example

```markdown
# Cam Carrillo

What I'm working on now, what's next, and what I've finished lately.

## Now

- 2026-12-01 Rev 2 motherboard bring-up
  - Thermistor front-end verified; high-voltage supply next.

## Next

- Incoming-inspection test for bare PCBs
- Interconnect board for the power chassis, see [the spec](https://example.com)

## Waiting on

- Second batch of boards from the fab

## Done

- 2026-12-05 Relay-controlled valves in the power chassis
```

## What each line becomes

| In `TASKS.md` | On the page |
|---|---|
| `# Name` (the first one) | The page's title, with the name's initials in a circle beside it |
| Lines under the name | The introduction under the title |
| `## Title` | A section, in the order the file has them |
| A line under `## Title`, before its tasks | A short description of the section |
| `- text`, `* text` or `1. text` | A task |
| `  - text`, indented under a task | A note under that task, in smaller type |
| `- 2026-12-08 text` | A task with its date beside it |
| `- [x] text`, `- [ ] text` | A task; a ticked one is struck through, except in Done |
| `<!-- ... -->` | Nothing: a comment for whoever edits the file |
| `---` | Nothing |

Within a line, `**bold**`, `*italic*`, `` `code` `` and `[text](https://...)` work, and
a bare `https://` address becomes a link. Links open in a new tab. Only `https://`,
`http://` and `mailto:` links are made; any other stays as plain text.

A line that continues an indented task or note, without a bullet of its own, joins
the line above it.

## Sections with a look of their own

- **Now**: each task is a card, and the heading has a pulsing marker. A date on a
  task here reads "since Dec 1". The titles `Doing`, `In progress`, `Current`,
  `Currently`, `This week`, `Today` and `Working on` look the same.
- **Done**: quieter, with a tick and the date first. Put the newest at the top. The
  titles `Finished`, `Completed`, `Recently done`, `Recently finished` and `Shipped`
  look the same.
- Any other title (`Next`, `Waiting on`, `Ideas`, ...) is a plain list.

A section with no tasks says "Nothing here right now." Each heading shows how many
tasks the section has.

## Dates

A date at the start of a task is `YYYY-MM-DD`, then a space, a colon or a dash. The
page shows it as `Dec 8`, and adds the year when it differs from the year the list
was last updated. A date that doesn't exist, such as `2026-02-30`, stays part of the
task's text, and `build.py` prints a warning naming its line.

The "Updated" date under the name is when `TASKS.md` was last committed. A change
only to the page's design doesn't move it.

## Checking a change

```bash
python build.py
```

writes `site/index.html`; open it in a browser. Any warnings name the line.

## Publishing a change

Commit and push to `main`. A push that changes only `TASKS.md` needs nothing more:
`.claude-rules.json` lists it as content-only, so the pre-push hook asks for no
version bump and no changelog entry. A push that changes any other file (the design,
the builder, the docs) needs both, as Claude Rules 3 and 5 require: a bump,

```bash
python "C:/Claude Rules/tools/versioning/bump_version.py" patch
```

and a dated entry in `CHANGELOG.md`. Claude Code does both when it pushes such a
change for you.

Editing `TASKS.md` on github.com, from a phone say, works too: committing there
publishes the page the same way. Pull before your next local change.

## Keep it public-safe

Anyone with the page's link can read it, and anyone can read `TASKS.md` and its
history in the public repository. Keep confidential detail out of it: customer names,
anything under NDA, personal matters, credentials.

## Asking Claude to do it

In Claude Code, in this folder: "add X to Next", "move the inspection test to Done",
"start a Waiting on section". Claude edits `TASKS.md`, checks that it builds without
warnings, then commits and pushes.
