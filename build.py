"""Build the task-list website from TASKS.md.

    python build.py              writes site/index.html
    python build.py --out DIR    writes DIR/index.html

TASKS.md is the only file to edit, and docs/editing-tasks.md describes it. In
short: the first "# Name" is the page's title and the lines under it its
introduction; each "## Section" (Now, Next, Done or any other) holds a bullet
list of tasks; a task may start with a date such as 2026-12-08; and bullets
indented under a task are its notes. template.html holds the page's HTML and CSS.

Only the standard library is used, so the GitHub Action that publishes the
site installs nothing.
"""
from __future__ import annotations

import argparse
import html
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent

#: Section titles with a look of their own; any other title is a plain list.
NOW_TITLES = {"now", "doing", "in progress", "current", "currently", "this week", "today", "working on"}
DONE_TITLES = {"done", "finished", "completed", "recently done", "recently finished", "shipped"}

HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
RULE = re.compile(r"^[ \t]*([-*_])(?:[ \t]*\1){2,}[ \t]*$")
ITEM = re.compile(r"^([ \t]*)(?:[-*+]|\d{1,3}[.)])[ \t]+(.*)$")
CHECKBOX = re.compile(r"^\[([ xX])\][ \t]+(.*)$")
LEADING_DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:[ \t]*[:|·–—-][ \t]*|[ \t]+)(\S.*)$")
COMMENT = re.compile(r"<!--.*?-->", re.S)

CODE = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\[([^\]\n]+)\]\(([^)\s]+)\)")
BARE_URL = re.compile(r"https?://[^\s<>()\[\]\"']*[^\s<>()\[\]\"'.,;:!?]")
BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*")
ITALIC = re.compile(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])|(?<![\w_])_(?=\S)(.+?)(?<=\S)_(?![\w_])")
SAFE_URL = re.compile(r"^(?:https?://|mailto:)", re.I)
KEPT = re.compile("\x00(\\d+)\x00")


@dataclass
class Task:
    """One bullet: its text (inline Markdown), an optional date, a tick, and its notes."""

    text: str
    when: date | None = None
    checked: bool = False
    notes: list[str] = field(default_factory=list)


@dataclass
class Section:
    """A "## Title" heading, any lines of text under it, and its tasks."""

    title: str
    intro: list[str] = field(default_factory=list)
    tasks: list[Task] = field(default_factory=list)

    @property
    def kind(self) -> str:
        """'now', 'done' or 'list': which look the section gets."""
        title = self.title.strip().lower()
        if title in NOW_TITLES:
            return "now"
        if title in DONE_TITLES:
            return "done"
        return "list"


@dataclass
class Page:
    """Everything TASKS.md says, and warnings about lines it could not use as written."""

    name: str = ""
    intro: list[str] = field(default_factory=list)
    sections: list[Section] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


# -- reading TASKS.md --------------------------------------------------------


def parse(text: str) -> Page:
    """Read the text of TASKS.md. A line it can't use as written gives a warning, never an error."""
    page = Page()
    section: Section | None = None
    task: Task | None = None
    in_paragraph = False
    # Blank out comments but keep their line breaks, so warnings name the right line.
    text = COMMENT.sub(lambda m: "\n" * m[0].count("\n"), text)
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.rstrip()
        if not line.strip() or RULE.match(line):
            in_paragraph = False
            continue
        heading = HEADING.match(line)
        if heading:
            title = heading[2].strip()
            if len(heading[1]) == 1 and not page.name:
                page.name = title
            else:
                section = Section(title)
                page.sections.append(section)
            task, in_paragraph = None, False
            continue
        item = ITEM.match(line)
        if item:
            in_paragraph = False
            body = item[2].strip()
            if not body:
                continue
            if len(item[1].expandtabs(4)) >= 2 and task is not None:
                task.notes.append(body)
                continue
            if section is None:
                section = Section("Tasks")
                page.sections.append(section)
            task = _task(body, number, page.warnings)
            section.tasks.append(task)
            continue
        words = line.strip()
        if task is not None and line[0] in " \t":
            # An indented line that isn't a bullet carries on the task, or its last note.
            if task.notes:
                task.notes[-1] += " " + words
            else:
                task.text += " " + words
            continue
        task = None
        paragraphs = page.intro if section is None else section.intro
        if in_paragraph:
            paragraphs[-1] += " " + words
        else:
            paragraphs.append(words)
        in_paragraph = True
    return page


def _task(body: str, number: int, warnings: list[str]) -> Task:
    """A task from a bullet's text: an optional [ ] or [x], then an optional date."""
    checked = False
    box = CHECKBOX.match(body)
    if box:
        checked, body = box[1] in "xX", box[2]
    when = None
    dated = LEADING_DATE.match(body)
    if dated:
        try:
            when, body = date.fromisoformat(dated[1]), dated[2]
        except ValueError:
            warnings.append(f"line {number}: {dated[1]} is not a real date, so it stays part of the task's text")
    return Task(body.strip(), when, checked)


# -- inline Markdown ---------------------------------------------------------


def inline(text: str) -> str:
    """HTML for one line of Markdown: `code`, [links](https://...), bare https:// addresses,
    **bold** and *italic*. Everything else is escaped. A link that isn't http(s) or
    mailto stays as plain text."""
    kept: list[str] = []

    def keep(fragment: str) -> str:
        kept.append(fragment)
        return f"\x00{len(kept) - 1}\x00"

    def link(label: str, url: str) -> str:
        href = html.escape(url, quote=True)
        return keep(f'<a href="{href}" target="_blank" rel="noopener noreferrer">{label}</a>')

    text = CODE.sub(lambda m: keep(f"<code>{html.escape(m[1])}</code>"), text)
    text = LINK.sub(lambda m: link(_emphasis(m[1]), m[2]) if SAFE_URL.match(m[2]) else m[0], text)
    text = BARE_URL.sub(lambda m: link(html.escape(m[0]), m[0]), text)
    text = _emphasis(text)
    while KEPT.search(text):  # a link's label can hold code, so restore until none is left
        text = KEPT.sub(lambda m: kept[int(m[1])], text)
    return text


def _emphasis(text: str) -> str:
    text = html.escape(text, quote=False)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    return ITALIC.sub(lambda m: f"<em>{m[1] or m[2]}</em>", text)


def plain(text: str) -> str:
    """The words of a line of Markdown without its markup (for the page's description)."""
    return html.unescape(re.sub(r"<[^>]+>", "", inline(text)))


# -- the page ----------------------------------------------------------------


def short_date(when: date, year: int) -> str:
    """'Dec 8', with the year added when it isn't the given year (the page's)."""
    text = f"{when:%b} {when.day}"
    return text if when.year == year else f"{text}, {when.year}"


def initials(name: str) -> str:
    """'CC' for 'Cam Carrillo': the first letters of the first and last words."""
    words = name.split()
    if not words:
        return "✓"
    return (words[0][0] + (words[-1][0] if len(words) > 1 else "")).upper()


def render(page: Page, updated: datetime, template: str) -> str:
    """The whole page, from template.html's $placeholders."""
    title = f"{page.name} — what I'm working on" if page.name else "What I'm working on"
    ids: set[str] = set()
    return Template(template).substitute(
        title=html.escape(title),
        description=html.escape(plain(page.intro[0]) if page.intro else title),
        name=html.escape(page.name or "Task list"),
        initials=html.escape(initials(page.name)),
        intro="".join(f'<p class="intro">{inline(p)}</p>' for p in page.intro),
        updated_iso=updated.isoformat(timespec="minutes"),
        updated=f"{updated:%b} {updated.day}, {updated.year}",
        sections="\n".join(_section(s, updated.year, ids) for s in page.sections),
    )


def _section(section: Section, year: int, ids: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", section.title.lower()).strip("-") or "section"
    sid, n = base, 2
    while sid in ids:
        sid, n = f"{base}-{n}", n + 1
    ids.add(sid)
    live = '<span class="live" aria-hidden="true"></span>' if section.kind == "now" else ""
    count = f' <span class="count">{len(section.tasks)}</span>' if section.tasks else ""
    intro = "".join(f'<p class="section-intro">{inline(p)}</p>' for p in section.intro)
    if section.tasks:
        items = (_task_html(t, year, section.kind) for t in section.tasks)
        body = '<ul class="tasks">\n' + "\n".join(items) + "\n</ul>"
    else:
        body = '<p class="empty">Nothing here right now.</p>'
    return (f'<section class="section section-{section.kind}" id="{sid}">\n'
            f"<h2>{live}{html.escape(section.title)}{count}</h2>\n{intro}{body}\n</section>")


def _task_html(task: Task, year: int, kind: str) -> str:
    when = ""
    if task.when:
        # In Now, a date says when the work started; elsewhere it stands alone.
        label = ("since " if kind == "now" else "") + short_date(task.when, year)
        when = f'<time class="date" datetime="{task.when.isoformat()}">{label}</time>'
    notes = ""
    if task.notes:
        notes = '<ul class="notes">' + "".join(f"<li>{inline(n)}</li>" for n in task.notes) + "</ul>"
    checked = " is-checked" if task.checked else ""
    return (f'<li class="task{checked}">{when}<div class="body">'
            f'<span class="title">{inline(task.text)}</span>{notes}</div></li>')


# -- building ----------------------------------------------------------------


def last_updated(source: Path) -> datetime:
    """When the task list last changed: its last commit, or the file's own time
    while it has changes that aren't committed yet (a local preview)."""

    def git(*args: str) -> str:
        done = subprocess.run(["git", *args], cwd=source.parent, capture_output=True, text=True, check=True)
        return done.stdout.strip()

    try:
        if not git("status", "--porcelain", "--", source.name):
            stamp = git("log", "-1", "--format=%cI", "--", source.name)
            if stamp:
                return datetime.fromisoformat(stamp)
    except (OSError, subprocess.CalledProcessError, ValueError):
        pass
    return datetime.fromtimestamp(source.stat().st_mtime).astimezone()


def build(source: Path, out: Path) -> tuple[Page, datetime]:
    """Write out/index.html from the task list at source; return what was read and its date."""
    page = parse(source.read_text(encoding="utf-8"))
    updated = last_updated(source)
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "index.html", "w", encoding="utf-8", newline="\n") as handle:
        handle.write(render(page, updated, template))
    return page, updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the task-list website from TASKS.md.")
    parser.add_argument("--source", type=Path, default=ROOT / "TASKS.md", help="the task list (default: TASKS.md)")
    parser.add_argument("--out", type=Path, default=ROOT / "site", help="where to write index.html (default: site)")
    args = parser.parse_args(argv)
    page, updated = build(args.source, args.out)
    tasks = sum(len(s.tasks) for s in page.sections)
    print(f"{args.out / 'index.html'}: {len(page.sections)} sections, {tasks} tasks, updated {updated:%Y-%m-%d %H:%M}")
    for warning in page.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
