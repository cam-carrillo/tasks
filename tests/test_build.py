"""Tests for build.py: reading TASKS.md, inline Markdown, and the page it makes.

    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import sys
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build  # noqa: E402

UPDATED = datetime(2026, 12, 8, 9, 30, tzinfo=timezone.utc)


def render(text: str) -> str:
    template = (build.ROOT / "template.html").read_text(encoding="utf-8")
    return build.render(build.parse(text), UPDATED, template)


class ParseTests(unittest.TestCase):
    def test_name_intro_sections_tasks_and_notes(self):
        page = build.parse(
            "# Cam\n"
            "\n"
            "First line\n"
            "carries on.\n"
            "\n"
            "## Now\n"
            "- First task\n"
            "  - a note\n"
            "    that wraps\n"
            "- Second task\n"
            "  carries on too\n"
            "## Done\n"
            "- 2026-12-08 Shipped it\n"
        )
        self.assertEqual(page.name, "Cam")
        self.assertEqual(page.intro, ["First line carries on."])
        self.assertEqual([s.title for s in page.sections], ["Now", "Done"])
        first, second = page.sections[0].tasks
        self.assertEqual((first.text, first.notes), ("First task", ["a note that wraps"]))
        self.assertEqual(second.text, "Second task carries on too")
        shipped = page.sections[1].tasks[0]
        self.assertEqual((shipped.when, shipped.text), (date(2026, 12, 8), "Shipped it"))
        self.assertEqual(page.warnings, [])

    def test_section_kinds(self):
        page = build.parse("## Now\n## In progress\n## Next\n## Done\n## Waiting on\n")
        self.assertEqual([s.kind for s in page.sections], ["now", "now", "list", "done", "list"])

    def test_checkbox_and_date_separators(self):
        page = build.parse("## Done\n- [x] 2026-01-02: One\n- 2026-01-03 — Two\n- [ ] Three\n")
        one, two, three = page.sections[0].tasks
        self.assertEqual((one.checked, one.when, one.text), (True, date(2026, 1, 2), "One"))
        self.assertEqual((two.when, two.text), (date(2026, 1, 3), "Two"))
        self.assertEqual((three.checked, three.when, three.text), (False, None, "Three"))

    def test_impossible_date_stays_in_the_text_with_a_warning(self):
        page = build.parse("## Next\n- 2026-13-40 Odd date\n")
        task = page.sections[0].tasks[0]
        self.assertEqual((task.when, task.text), (None, "2026-13-40 Odd date"))
        self.assertEqual(len(page.warnings), 1)
        self.assertIn("line 2", page.warnings[0])

    def test_comments_are_skipped_and_line_numbers_kept(self):
        page = build.parse("<!--\n- hidden\n-->\n## Next\n- shown\n- 2026-02-30 bad\n")
        self.assertEqual([t.text for t in page.sections[0].tasks], ["shown", "2026-02-30 bad"])
        self.assertIn("line 6", page.warnings[0])

    def test_bullets_before_any_heading_get_a_section(self):
        page = build.parse("- loose task\n")
        self.assertEqual(page.sections[0].title, "Tasks")
        self.assertEqual(page.sections[0].tasks[0].text, "loose task")

    def test_numbered_items_and_horizontal_rules(self):
        page = build.parse("## Next\n1. One\n2) Two\n---\n- - -\n")
        self.assertEqual([t.text for t in page.sections[0].tasks], ["One", "Two"])
        self.assertEqual(page.sections[0].intro, [])


class InlineTests(unittest.TestCase):
    def test_html_is_escaped(self):
        self.assertEqual(build.inline("<b>x</b> & y"), "&lt;b&gt;x&lt;/b&gt; &amp; y")

    def test_bold_italic_code_and_links(self):
        out = build.inline("**Bold**, *it*, `a<b>` and [spec](https://example.com/x?a=1&b=2)")
        self.assertIn("<strong>Bold</strong>", out)
        self.assertIn("<em>it</em>", out)
        self.assertIn("<code>a&lt;b&gt;</code>", out)
        self.assertIn('<a href="https://example.com/x?a=1&amp;b=2" target="_blank" '
                      'rel="noopener noreferrer">spec</a>', out)

    def test_unsafe_link_stays_text(self):
        out = build.inline("[x](javascript:alert(1))")
        self.assertNotIn("<a", out)
        self.assertIn("[x](javascript:alert(1))", out)

    def test_bare_url_leaves_trailing_punctuation_out(self):
        out = build.inline("See https://example.com/a_b.")
        self.assertIn('href="https://example.com/a_b"', out)
        self.assertTrue(out.endswith("</a>."))

    def test_underscores_inside_words_are_not_italic(self):
        self.assertEqual(build.inline("file_name_here"), "file_name_here")

    def test_code_inside_a_link(self):
        self.assertIn("><code>x</code></a>", build.inline("[`x`](https://example.com)"))


class RenderTests(unittest.TestCase):
    def test_short_date_adds_the_year_only_when_it_differs(self):
        self.assertEqual(build.short_date(date(2026, 3, 4), 2026), "Mar 4")
        self.assertEqual(build.short_date(date(2025, 12, 1), 2026), "Dec 1, 2025")

    def test_initials(self):
        self.assertEqual(build.initials("Cam Carrillo"), "CC")
        self.assertEqual(build.initials("Cam"), "C")
        self.assertEqual(build.initials(""), "✓")

    def test_page_from_the_real_template(self):
        out = render("# Cam Carrillo\n\nIntro.\n\n## Now\n- Doing it\n## Next\n## Done\n- 2026-12-08 Did it\n")
        self.assertIn("<title>Cam Carrillo — what I&#x27;m working on</title>", out)
        self.assertIn('<meta name="description" content="Intro.">', out)
        self.assertIn('class="section section-now" id="now"', out)
        self.assertIn('<p class="empty">Nothing here right now.</p>', out)
        self.assertIn('<time class="date" datetime="2026-12-08">Dec 8</time>', out)
        self.assertIn('<time datetime="2026-12-08T09:30+00:00">Dec 8, 2026</time>', out)
        self.assertIn(">CC<", out)

    def test_page_has_the_theme_fonts_and_background_animation(self):
        out = render("# Cam\n## Now\n- Doing it\n")
        self.assertIn('<canvas class="fx" aria-hidden="true"></canvas>', out)
        self.assertIn("family=Archivo", out)
        self.assertIn("--accent: #4FA393;", out)
        self.assertIn("prefers-reduced-motion: reduce", out)

    def test_a_date_in_now_reads_since(self):
        out = render("## Now\n- 2026-12-01 Bring-up\n## Next\n- 2026-12-20 Review\n")
        self.assertIn('datetime="2026-12-01">since Dec 1</time>', out)
        self.assertIn('datetime="2026-12-20">Dec 20</time>', out)

    def test_duplicate_section_titles_get_unique_ids(self):
        out = render("## Notes\n- a\n## Notes\n- b\n")
        self.assertIn('id="notes"', out)
        self.assertIn('id="notes-2"', out)


if __name__ == "__main__":
    unittest.main()
